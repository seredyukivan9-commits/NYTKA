#!/usr/bin/env python3
"""Генерує інформаційні сторінки: Про нас, Контакти, Оплата і доставка,
Гарантія/обмін/повернення, Політика конфіденційності.

Контакти — зі scripts/sitedata.py, тарифи доставки та реквізити — зі
scripts/build-checkout-pages.py (ті самі, що бачить покупець у кошику).

Запуск з кореня репозиторію:  python3 scripts/build-info-pages.py
"""
import html
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sitedata import CONTACTS as C, address_line, footer_html, hours_line  # noqa: E402


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bpp = _load("bpp", "build-product-pages.py")
chk = _load("chk", "build-checkout-pages.py")
SHIPPING, PAYEE, CUTOFF = chk.SHIPPING, chk.PAYEE, chk.CUTOFF_HOUR
SITE = "https://www.nytka.store"
UPDATED = "26 грудня 2026"
esc = html.escape

CSS = """
.wide{max-width:900px}
main{padding-top:8px}
.updated{font-size:13px;color:var(--text-mute);margin-bottom:22px}
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius-sm);padding:18px 20px;margin:16px 0}
.card p:last-child{margin-bottom:0}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:16px 0}
table.t{width:100%;border-collapse:collapse;margin:14px 0 20px;font-size:15px}
table.t th,table.t td{text-align:left;padding:11px 10px;border-bottom:1px solid var(--border);vertical-align:top}
table.t th{color:var(--text-mute);font-weight:500;font-size:13px}
.tw{overflow-x:auto}
dl.kv{display:grid;grid-template-columns:minmax(150px,max-content) 1fr;gap:10px 22px;margin:0}
dl.kv dt{color:var(--text-mute)}
dl.kv dd{margin:0;word-break:break-word}
ol.steps{padding-left:22px}
ol.steps li{margin-bottom:10px;color:#E5E5E5}
main li{color:#E5E5E5;margin-bottom:6px}
.map{border:0;width:100%;height:340px;border-radius:var(--radius-sm);margin-top:10px;filter:grayscale(.2)}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 10px}
.toc a{border:1px solid var(--border);border-radius:30px;padding:6px 14px;font-size:13px;color:#fff;background:var(--card)}
@media(max-width:560px){dl.kv{grid-template-columns:1fr;gap:2px}dl.kv dd{margin-bottom:10px}}
"""


def page(slug, title, h1, desc, body, jsonld=None, crumb=None):
    pixels, style, header, _footer, noscript = bpp.template_parts()
    header = header.replace('href="../../', 'href="../').replace('src="../../', 'src="../')
    url = f"{SITE}/{slug}/"
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Головна", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": crumb or h1, "item": url}]}
    ld = [crumbs] + (jsonld or [])
    ld_html = "\n".join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False, indent=1)}\n</script>' for x in ld)
    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
{pixels}
<link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="../images/favicon-32.png">
<link rel="apple-touch-icon" href="../images/favicon-192.png">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="uk_UA">
<meta property="og:site_name" content="NYTKA">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/images/og-cover.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
{ld_html}
<style>{style}{CSS}</style>
</head>
<body>
{noscript}

{header}

<div class="container wide">
  <nav class="crumbs" aria-label="Хлібні крихти"><a href="../">Головна</a> / {esc(crumb or h1)}</nav>
</div>

<main class="container wide">
  <h1>{esc(h1)}</h1>
{body}
</main>

{footer_html("../")}
</body>
</html>
"""


# ------------------------------------------------------------------ helpers
def contacts_card():
    hours = "<br>".join(f"{d}: {h}" for d, h in C["hours"])
    return f"""  <div class="card"><dl class="kv">
    <dt>Продавець</dt><dd>{C['legal_name']}</dd>
    <dt>РНОКПП</dt><dd>{C['tax_id']}</dd>
    <dt>Телефон</dt><dd><a href="tel:{C['phone_href']}">{C['phone']}</a></dd>
    <dt>Email</dt><dd><a href="mailto:{C['email']}">{C['email']}</a></dd>
    <dt>Telegram</dt><dd><a href="https://t.me/{C['telegram']}" target="_blank" rel="noopener">@{C['telegram']}</a></dd>
    <dt>Адреса</dt><dd>{esc(address_line())}</dd>
    <dt>Графік роботи</dt><dd>{hours}</dd>
  </dl></div>"""


def tier_text(tiers):
    out, prev = [], 0
    for kg, price in tiers:
        out.append(f"{prev}–{kg} кг — ≈{price} грн" if prev else f"до {kg} кг — ≈{price} грн")
        prev = kg
    return "<br>".join(out)


def org_jsonld():
    addr = {"@type": "PostalAddress", "addressCountry": "UA", "addressRegion": "Волинська область",
            "addressLocality": C["city"]}
    if C["street"]:
        addr["streetAddress"] = C["street"]
    if C["postal_code"]:
        addr["postalCode"] = C["postal_code"]
    return {
        "@context": "https://schema.org", "@type": "Store", "name": "NYTKA", "url": f"{SITE}/",
        "image": f"{SITE}/images/og-cover.jpg", "logo": f"{SITE}/images/favicon-192.png",
        "legalName": C["legal_name"], "taxID": C["tax_id"],
        "telephone": "+380666914733", "email": C["email"], "address": addr,
        "openingHours": C["hours_schema"], "foundingDate": str(C["since"]),
        "currenciesAccepted": "UAH", "paymentAccepted": "Накладений платіж, банківський переказ (IBAN), готівка при самовивозі",
        "areaServed": "UA",
        "sameAs": [f"https://t.me/{C['telegram']}", C["instagram"]],
    }


# ------------------------------------------------------------------ pages
def about():
    body = f"""  <p class="lead">NYTKA — український магазин філаменту для 3D-друку з міста {C['city']}. Ми продаємо PETG і PLA під власним брендом NYTKA і відправляємо замовлення по всій Україні.</p>

  <h2>Як усе почалося</h2>
  <p>Історія NYTKA почалася з однієї зіпсованої ночі. Чотирнадцятигодинний друк, до фінішу лишається двадцять хвилин — і котушка закінчується. Деталь у смітник, ранок зіпсований, а на полиці ще три напівпорожні кілограмові котушки різного діаметра.</p>
  <p>Тоді ми зрозуміли, чого бракує тим, хто друкує багато: великої котушки, на яку можна поставити довгий друк і забути, стабільного діаметра, щоб не ловити пропуски шарів, і чесної ціни за кілограм. Так у {C['since']} році з'явилася NYTKA — «нитка», з якої починається кожна надрукована річ.</p>

  <h2>На чому ми спеціалізуємось</h2>
  <ul>
    <li><b>PETG у котушках по 3 кг</b> — міцний, вологостійкий пластик для функціональних деталей, корпусів і виробів для вулиці. Великий формат вигідніший за ціною кілограма і рідше потребує заміни посеред друку.</li>
    <li><b>PLA+ та PLA Silk у котушках по 1 кг</b> — для прототипів, фігурок, декору та першого друку.</li>
    <li><b>Діаметр 1.75 мм з точністю ±0.02 мм</b> — стандарт для більшості домашніх і професійних FDM-принтерів.</li>
  </ul>
  <p>Каталог: <a href="../petg-filament/">PETG філамент</a> · <a href="../pla-filament/">PLA філамент</a></p>

  <h2>Для кого ми працюємо</h2>
  <ul>
    <li><b>Друкарі-аматори</b>, які хочуть стабільний пластик без сюрпризів.</li>
    <li><b>Майстерні та бізнес</b>, що друкують серійно, — для них <a href="../opt/">оптові ціни</a> від 10 котушок.</li>
    <li><b>Військові та волонтери</b>, які друкують для фронту, — для них діють <a href="../opt/#zsu">спеціальні ціни</a>.</li>
  </ul>

  <h2>Як ми працюємо</h2>
  <ul>
    <li>Відправляємо замовлення в день оформлення (у робочі дні до {CUTOFF}:00) Новою Поштою або Укрпоштою, у Ковелі можливий самовивіз.</li>
    <li>Оплата при отриманні або за реквізитами на рахунок ФОП — <a href="../oplata-i-dostavka/">докладніше про оплату і доставку</a>.</li>
    <li>Допомагаємо підібрати параметри друку під ваш принтер — пишіть у <a href="https://t.me/{C['telegram']}" target="_blank" rel="noopener">Telegram</a>.</li>
    <li>Якщо котушка виявилась бракованою — замінимо або повернемо гроші: <a href="../garantiya-ta-povernennya/">умови гарантії</a>.</li>
  </ul>

  <h2>Продавець</h2>
{contacts_card()}
  <p><a href="../kontakty/">Усі контакти →</a></p>"""
    return page("pro-nas", "Про нас — NYTKA, філамент для 3D-друку з Ковеля", "Про нас",
                f"NYTKA — український магазин філаменту для 3D-друку з м. {C['city']}: PETG 3 кг і PLA 1 кг, точність ±0.02 мм, відправка по всій Україні.",
                body, [org_jsonld()])


def contacts():
    map_q = f"{C['street']}, {C['city']}, Волинська область, Україна" if C["street"] else f"{C['city']}, Волинська область, Україна"
    from urllib.parse import quote
    body = f"""  <p class="lead">Зв'яжіться з нами зручним способом — відповідаємо в робочі години.</p>
{contacts_card()}

  <h2>Як з нами зв'язатися</h2>
  <div class="grid2">
    <div class="card"><b>Телефон</b><p style="margin:6px 0 0"><a href="tel:{C['phone_href']}">{C['phone']}</a><br><span style="color:var(--text-mute);font-size:14px">{esc(hours_line())}</span></p></div>
    <div class="card"><b>Email</b><p style="margin:6px 0 0"><a href="mailto:{C['email']}">{C['email']}</a><br><span style="color:var(--text-mute);font-size:14px">Для замовлень, гарантії та повернень</span></p></div>
    <div class="card"><b>Telegram</b><p style="margin:6px 0 0"><a href="https://t.me/{C['telegram']}" target="_blank" rel="noopener">@{C['telegram']}</a><br><span style="color:var(--text-mute);font-size:14px">Швидкі питання та підбір пластику</span></p></div>
    <div class="card"><b>Instagram</b><p style="margin:6px 0 0"><a href="{C['instagram']}" target="_blank" rel="noopener">@nytka.filament</a><br><span style="color:var(--text-mute);font-size:14px">Новинки та приклади друку</span></p></div>
  </div>

  <h2>Адреса та самовивіз</h2>
  <p>{esc(address_line())}</p>
  <p>Замовлення можна забрати самостійно в м. {C['city']} у робочі години за попередньою домовленістю — оберіть «Самовивіз» під час <a href="../cart/">оформлення замовлення</a>, і менеджер узгодить з вами час видачі.</p>
  <iframe class="map" title="NYTKA на карті — м. {C['city']}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={quote(map_q)}&amp;output=embed"></iframe>

  <h2>Графік роботи</h2>
  <table class="t"><tbody>
{''.join(f'    <tr><td>{d}</td><td>{h}</td></tr>' + chr(10) for d, h in C['hours'])}  </tbody></table>
  <p>Замовлення на сайті приймаються цілодобово. Оформлені після {CUTOFF}:00 або у вихідні відправляємо наступного робочого дня.</p>"""
    return page("kontakty", "Контакти NYTKA — телефон, email, адреса в Ковелі", "Контакти",
                f"Контакти магазину NYTKA: {C['legal_name']}, РНОКПП {C['tax_id']}, тел. {C['phone']}, {C['email']}, м. {C['city']}, Волинська обл. Графік роботи та самовивіз.",
                body, [org_jsonld()])


def delivery():
    rows = []
    for k, s in SHIPPING.items():
        if s.get("pickup"):
            rows.append(f"    <tr><td><b>{esc(s['label'])}</b><br><span style='color:var(--text-mute);font-size:13px'>за попередньою домовленістю</span></td><td>Безкоштовно</td><td>Готове до видачі в день відправки</td></tr>")
        else:
            rows.append(f"    <tr><td><b>{esc(s['label'])}</b></td><td>{tier_text(s['tiers'])}</td><td>{s['days'][0]}–{s['days'][1]} дні після відправки</td></tr>")
    cod_fix, cod_pct = SHIPPING["np_branch"]["cod"]
    body = f"""  <p class="updated">Останнє оновлення: {UPDATED}</p>
  <div class="toc"><a href="#oplata">Оплата</a><a href="#rekvizyty">Реквізити</a><a href="#dostavka">Доставка</a><a href="#vidpravka">Терміни відправки</a><a href="#heohrafiya">Географія</a></div>

  <h2 id="oplata">Способи оплати</h2>
  <div class="grid2">
    <div class="card"><b>Накладений платіж (післяплата)</b><p style="margin:6px 0 0">Оплата при отриманні у відділенні, поштоматі або кур'єру Нової Пошти чи у відділенні Укрпошти. Передоплата не потрібна. Перевізник стягує з покупця комісію за грошовий переказ — орієнтовно {cod_fix} грн + {cod_pct*100:g}% від суми.</p></div>
    <div class="card"><b>Оплата за реквізитами (IBAN)</b><p style="margin:6px 0 0">Передоплата на рахунок ФОП з будь-якого банку. Реквізити, призначення платежу та сума автоматично показуються одразу після оформлення замовлення. Без комісії перевізника. Відправляємо після зарахування оплати.</p></div>
    <div class="card"><b>Оплата при самовивозі</b><p style="margin:6px 0 0">Під час отримання замовлення в м. {C['city']} — без комісій.</p></div>
  </div>
  <p>Онлайн-оплата банківською карткою на сайті наразі недоступна. Ціни вказані в гривнях; від 10 котушок у замовленні діє ціна 900 грн за котушку.</p>

  <h2 id="rekvizyty">Банківські реквізити</h2>
  <div class="card"><dl class="kv">
    <dt>Отримувач</dt><dd>{PAYEE['name']}</dd>
    <dt>Код отримувача (РНОКПП)</dt><dd>{PAYEE['code']}</dd>
    <dt>IBAN</dt><dd>{PAYEE['iban']}</dd>
    <dt>Банк</dt><dd>{PAYEE['bank']}</dd>
    <dt>Валюта</dt><dd>UAH</dd>
    <dt>Призначення платежу</dt><dd>Оплата за замовлення № [номер замовлення], {PAYEE['vat']}</dd>
  </dl></div>
  <p>Номер замовлення і точну суму до оплати ви побачите на сторінці підтвердження одразу після оформлення. Сума включає вартість товарів; доставку сплачуєте перевізнику при отриманні.</p>

  <h2>Передоплата чи післяплата</h2>
  <ul>
    <li><b>Післяплата</b> — доступна для всіх способів доставки, без передоплати. Ви оглядаєте посилку у відділенні й оплачуєте товар і комісію перевізника.</li>
    <li><b>Передоплата за реквізитами</b> — замовлення відправляється після зарахування коштів (зазвичай до 1 робочого дня). Якщо товару не виявиться в наявності, повернемо оплату повністю протягом 3 робочих днів.</li>
    <li>Для замовлень зі <a href="../opt/#zsu">спецціною для військових і волонтерів</a> менеджер спершу перераховує суму — оплачуйте після підтвердження.</li>
  </ul>

  <h2 id="dostavka">Служби та вартість доставки</h2>
  <p>Доставляємо Новою Поштою (на відділення, у поштомат або кур'єром за адресою) та Укрпоштою (на відділення). У м. {C['city']} доступний самовивіз.</p>
  <div class="tw"><table class="t">
    <thead><tr><th>Спосіб</th><th>Орієнтовна вартість</th><th>Термін доставки</th></tr></thead>
    <tbody>
{chr(10).join(rows)}
    </tbody>
  </table></div>
  <p><b>Як розраховується вартість.</b> Доставку оплачує покупець при отриманні за тарифами перевізника. Вартість залежить від ваги посилки (котушка PETG 3 кг ≈ 3,3 кг з пакуванням, PLA 1 кг ≈ 1,3 кг), способу доставки та оголошеної вартості. У таблиці — орієнтовні суми; точну суму покаже перевізник при отриманні. Ту саму орієнтовну вартість ви бачите в кошику до підтвердження замовлення.</p>
  <p><b>Безкоштовна доставка</b> не передбачена. Самовивіз — безкоштовний.</p>

  <h2 id="vidpravka">Терміни обробки та відправлення</h2>
  <ul>
    <li>Замовлення, оформлені в робочий день (Пн–Пт) до {CUTOFF}:00, відправляємо того ж дня; після {CUTOFF}:00, у суботу чи неділю — наступного робочого дня.</li>
    <li>При оплаті за реквізитами — після зарахування оплати.</li>
    <li>Після відправки надсилаємо номер ТТН для відстеження посилки.</li>
    <li>Орієнтовна доставка: Нова Пошта — 1–2 дні, Укрпошта — 2–4 дні після відправки. Конкретні дати показуються в кошику та на сторінці підтвердження.</li>
  </ul>

  <h2 id="heohrafiya">Географія доставки</h2>
  <p>Доставляємо по всій території України, де працюють Нова Пошта та Укрпошта. Доставка на тимчасово окуповані території та в населені пункти, де перевізники тимчасово не працюють, неможлива. Міжнародну доставку наразі не здійснюємо.</p>

  <h2>Питання щодо оплати і доставки</h2>
{contacts_card()}
  <p>Детальніше — у <a href="../oferta/">публічній оферті</a> та на сторінці <a href="../garantiya-ta-povernennya/">гарантії, обміну і повернення</a>.</p>"""
    return page("oplata-i-dostavka", "Оплата і доставка — NYTKA", "Оплата і доставка",
                "Способи оплати (післяплата, IBAN), реквізити, служби та вартість доставки Нова Пошта і Укрпошта, кур'єр, самовивіз у Ковелі, терміни відправки по Україні.",
                body)


def warranty():
    body = f"""  <p class="updated">Останнє оновлення: {UPDATED}</p>
  <div class="toc"><a href="#harantiya">Гарантія</a><a href="#povernennya">Повернення та обмін</a><a href="#nenalezhna">Брак</a><a href="#yak">Як оформити</a><a href="#koshty">Повернення коштів</a></div>
  <p>Ми хочемо, щоб кожна котушка NYTKA друкувала без сюрпризів. Якщо щось пішло не так — напишіть нам, вирішимо швидко. Умови нижче відповідають Закону України «Про захист прав споживачів».</p>

  <h2 id="harantiya">Гарантія</h2>
  <p>Гарантійний строк на філамент NYTKA — <b>6 місяців з дня отримання</b> за умови правильного зберігання. Протягом цього строку ми безкоштовно замінимо котушку або повернемо гроші, якщо виявиться виробничий дефект:</p>
  <ul>
    <li>діаметр нитки виходить за межі заявленого допуску ±0.02 мм;</li>
    <li>нитка переплутана на котушці або має перехльости, через які подача зупиняється;</li>
    <li>розриви, стоншення, сторонні включення чи бульбашки в новій котушці;</li>
    <li>колір, матеріал або вага не відповідають замовленню;</li>
    <li>котушка пошкоджена під час транспортування (фіксуйте пошкодження у відділенні перевізника).</li>
  </ul>
  <p><b>Гарантія не поширюється</b> на випадки, коли пластик зіпсувався через неправильне зберігання (вологість, пряме сонце, нагрів), механічні пошкодження після отримання, а також на проблеми друку, спричинені налаштуваннями принтера. Ми безкоштовно допоможемо з налаштуваннями — це часто вирішує питання без повернення.</p>
  <p>Рекомендації щодо зберігання: тримайте котушку в герметичному пакеті чи контейнері з силікагелем, подалі від сонця й нагрівальних приладів. Докладніше — у статті <a href="../blog/yak-zberigaty-filament/">як зберігати і сушити філамент</a>.</p>

  <h2 id="povernennya">Обмін і повернення товару належної якості</h2>
  <ul>
    <li>Ви можете обміняти або повернути товар належної якості протягом <b>14 днів</b> з дня отримання, не рахуючи дня покупки.</li>
    <li>Товар має бути невикористаним, у неушкодженій заводській упаковці, зі збереженим товарним виглядом і маркуванням. Філамент гігроскопічний, тому котушка з розкритою герметичною упаковкою втрачає споживчі властивості й поверненню як товар належної якості не підлягає.</li>
    <li>Зворотну доставку оплачує покупець.</li>
    <li>Якщо замовлення оплачувалось післяплатою, вартість доставки та комісія перевізника за переказ не повертаються — ці кошти отримав перевізник.</li>
  </ul>

  <h2 id="nenalezhna">Повернення товару неналежної якості (брак)</h2>
  <ul>
    <li>Якщо виявили дефект — повідомте нас протягом гарантійного строку (6 місяців). Дефект часто видно лише під час друку, тому приймаємо й розпаковані, частково використані котушки з виробничим браком.</li>
    <li>На ваш вибір: <b>заміна</b> на таку саму котушку, <b>заміна</b> на інший товар з перерахунком ціни або <b>повернення коштів</b>.</li>
    <li>Усі витрати на доставку бракованого товару до нас і відправку заміни оплачуємо ми. Якщо ви вже сплатили доставку — компенсуємо її.</li>
    <li>Якщо брак очевидний з фото чи відео, часто відправляємо заміну одразу, без повернення котушки.</li>
  </ul>

  <h2 id="yak">Як оформити повернення або обмін — покроково</h2>
  <ol class="steps">
    <li>Напишіть нам у <a href="https://t.me/{C['telegram']}" target="_blank" rel="noopener">Telegram @{C['telegram']}</a>, на <a href="mailto:{C['email']}">{C['email']}</a> або зателефонуйте <a href="tel:{C['phone_href']}">{C['phone']}</a>. Вкажіть номер замовлення, ПІБ, телефон і причину повернення.</li>
    <li>Для браку додайте фото або відео дефекту (етикетка котушки, проблемна ділянка нитки, результат друку).</li>
    <li>Ми відповімо протягом 1 робочого дня, погодимо спосіб вирішення та надамо дані для відправки.</li>
    <li>Відправте товар Новою Поштою на адресу для повернення (нижче). Для браку — оформимо відправку за наш рахунок.</li>
    <li>Після отримання й перевірки товару ми відправимо заміну або повернемо кошти.</li>
  </ol>

  <h2>Адреса для повернення</h2>
  <div class="card"><dl class="kv">
    <dt>Отримувач</dt><dd>{C['legal_name']}, тел. {C['phone']}</dd>
    <dt>Перевізник</dt><dd>Нова Пошта</dd>
    <dt>Місто</dt><dd>м. {C['city']}, Волинська обл., Україна</dd>
    <dt>Відділення</dt><dd>номер відділення надаємо під час погодження повернення</dd>
  </dl></div>
  <p>Будь ласка, не відправляйте товар без попереднього погодження — так ми зможемо швидше його ідентифікувати.</p>

  <h2 id="koshty">Способи та терміни повернення коштів</h2>
  <ul>
    <li>Кошти повертаємо <b>протягом 7 календарних днів</b> з дня отримання поверненого товару (для браку, підтвердженого фото, — з дня погодження).</li>
    <li>Повернення здійснюється банківським переказом на картку або рахунок IBAN, які вкаже покупець.</li>
    <li>Якщо оплата була за реквізитами, але товару не виявилось у наявності — повертаємо оплату повністю протягом 3 робочих днів.</li>
  </ul>

  <h2>Контакти з питань гарантії та повернення</h2>
{contacts_card()}
  <p>Детальніше — у <a href="../oferta/">публічній оферті</a>.</p>"""
    return page("garantiya-ta-povernennya", "Гарантія, обмін і повернення — NYTKA", "Гарантія, обмін і повернення",
                "Гарантія 6 місяців на філамент NYTKA, обмін і повернення протягом 14 днів, повернення браку за наш рахунок, покрокова процедура, адреса та терміни повернення коштів.",
                body, crumb="Гарантія, обмін і повернення")


def privacy():
    body = f"""  <p class="updated">Останнє оновлення: {UPDATED}</p>
  <p>Ця політика пояснює, які персональні дані збирає інтернет-магазин NYTKA на сайті nytka.store, як ми їх використовуємо, зберігаємо й захищаємо, а також які файли cookie та сервіси аналітики працюють на сайті. Політика складена відповідно до Закону України «Про захист персональних даних».</p>

  <h2>1. Хто обробляє ваші дані</h2>
  <p>Володілець персональних даних — {C['legal_name']}, РНОКПП {C['tax_id']}, {esc(address_line())} (далі — «Продавець»). Контакти: <a href="mailto:{C['email']}">{C['email']}</a>, <a href="tel:{C['phone_href']}">{C['phone']}</a>.</p>

  <h2>2. Які дані ми збираємо</h2>
  <p><b>Під час оформлення замовлення</b> (реєстрація не потрібна):</p>
  <ul>
    <li>ім'я, прізвище, номер телефону;</li>
    <li>email — за бажанням;</li>
    <li>спосіб доставки, місто, відділення/поштомат або адреса для кур'єра;</li>
    <li>спосіб оплати, склад і сума замовлення, коментар;</li>
    <li>позначка «військовий / волонтер», якщо ви її обрали.</li>
  </ul>
  <p><b>Автоматично</b>: технічні дані про відвідування (IP-адреса, тип браузера і пристрою, переглянуті сторінки, дії на сайті) — через файли cookie та пікселі аналітики (розділ 6) і журнали хостингу.</p>
  <p>Ми не збираємо і не зберігаємо дані банківських карток — онлайн-оплата карткою на сайті не здійснюється.</p>

  <h2>3. Мета та підстави обробки</h2>
  <ul>
    <li><b>Виконання замовлення</b> — підтвердження, відправка, зв'язок щодо доставки, гарантії та повернень (виконання договору купівлі-продажу).</li>
    <li><b>Бухгалтерський і податковий облік</b> — виконання вимог законодавства.</li>
    <li><b>Аналітика й реклама</b> — вимірювання ефективності реклами та покращення сайту (ваша згода, яку ви можете відкликати, заблокувавши cookie).</li>
  </ul>

  <h2>4. Кому ми передаємо дані</h2>
  <ul>
    <li><b>Перевізникам</b> (ТОВ «Нова Пошта», АТ «Укрпошта») — ім'я, телефон і адреса доставки для оформлення накладної.</li>
    <li><b>Telegram</b> — дані замовлення надходять менеджеру в захищений Telegram-чат через серверну функцію сайту.</li>
    <li><b>Хостинг Vercel</b> — обробляє технічні запити до сайту (IP-адреса, журнали доступу).</li>
    <li><b>Нова Пошта API</b> — коли ви вводите назву міста чи номер відділення, текст запиту надсилається до довідника Нової Пошти для підказок.</li>
    <li><b>Meta і TikTok</b> — знеособлені події відвідування для аналітики реклами (розділ 6).</li>
  </ul>
  <p>Ми не продаємо персональні дані і не передаємо їх іншим особам, крім випадків, передбачених законом.</p>

  <h2>5. Зберігання та захист</h2>
  <ul>
    <li>Сайт не має власної бази даних клієнтів. Замовлення зберігаються в Telegram-чаті Продавця та в обліковій документації.</li>
    <li>Дані замовлень зберігаються не довше, ніж потрібно для виконання замовлення, гарантійних зобов'язань і вимог податкового обліку — до 3 років, після чого видаляються.</li>
    <li>Передача даних із сайту відбувається через захищене з'єднання HTTPS; доступ до замовлень має лише Продавець.</li>
  </ul>

  <h2>6. Файли cookie, локальне сховище та аналітика</h2>
  <p>Cookie — невеликі файли, які браузер зберігає на вашому пристрої. На сайті використовуються:</p>
  <div class="tw"><table class="t">
    <thead><tr><th>Що</th><th>Навіщо</th><th>Строк</th></tr></thead>
    <tbody>
      <tr><td><b>Локальне сховище браузера</b> (localStorage / sessionStorage: кошик, останнє замовлення)</td><td>Необхідні для роботи кошика та сторінки підтвердження. Не передаються на сервер, доки ви не оформите замовлення.</td><td>До очищення браузера</td></tr>
      <tr><td><b>Meta Pixel</b> (cookie <code>_fbp</code>, <code>_fbc</code>)</td><td>Аналітика реклами у Facebook та Instagram: перегляди сторінок і товарів, додавання в кошик, оформлення замовлення та його сума.</td><td>До 90 днів</td></tr>
      <tr><td><b>TikTok Pixel</b> (cookie <code>_ttp</code>, <code>ttcsid</code>)</td><td>Аналітика реклами в TikTok: ті самі події; номер телефону, якщо використовується, передається лише в зашифрованому (хешованому) вигляді.</td><td>До 13 місяців</td></tr>
      <tr><td><b>Google Fonts, Google Maps</b></td><td>Завантаження шрифтів і карти на сторінці контактів; Google може отримувати вашу IP-адресу.</td><td>—</td></tr>
    </tbody>
  </table></div>
  <p>Google Analytics та інші трекери на сайті не використовуються. Ви можете заборонити або видалити cookie в налаштуваннях браузера чи скористатися блокувальником реклами — сайт і кошик працюватимуть і без cookie аналітики. Докладніше про обробку даних: <a href="https://www.facebook.com/privacy/policy/" target="_blank" rel="noopener">політика Meta</a>, <a href="https://www.tiktok.com/legal/page/row/privacy-policy/uk" target="_blank" rel="noopener">політика TikTok</a>, <a href="https://policies.google.com/privacy?hl=uk" target="_blank" rel="noopener">політика Google</a>.</p>

  <h2>7. Ваші права</h2>
  <p>Відповідно до статті 8 Закону «Про захист персональних даних» ви маєте право знати, які ваші дані обробляються, отримати їх копію, вимагати виправлення чи видалення, відкликати згоду на обробку та звернутися зі скаргою до Уповноваженого Верховної Ради України з прав людини. Для цього напишіть на <a href="mailto:{C['email']}">{C['email']}</a> або в Telegram <a href="https://t.me/{C['telegram']}" target="_blank" rel="noopener">@{C['telegram']}</a> — відповімо протягом 30 днів.</p>

  <h2>8. Зміни до політики</h2>
  <p>Ми можемо оновлювати цю політику. Актуальна версія завжди доступна на цій сторінці, дата оновлення вказана вгорі.</p>

  <h2>Контакти щодо персональних даних</h2>
{contacts_card()}"""
    return page("privacy-policy", "Політика конфіденційності — NYTKA", "Політика конфіденційності",
                "Як магазин NYTKA збирає, використовує, зберігає та захищає персональні дані покупців; файли cookie, Meta Pixel, TikTok Pixel; ваші права.",
                body)


def main():
    pages = {"pro-nas": about(), "kontakty": contacts(), "oplata-i-dostavka": delivery(),
             "garantiya-ta-povernennya": warranty(), "privacy-policy": privacy()}
    for slug, content in pages.items():
        f = ROOT / slug / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
        print("Записано", f"{slug}/index.html")


if __name__ == "__main__":
    main()
