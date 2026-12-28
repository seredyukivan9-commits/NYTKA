"""Спільні дані сайту NYTKA: контакти продавця і футер.

Контакти мають збігатися з Google Merchant Center — змінюйте їх тільки тут,
потім перезапустіть генератори (див. README у scripts/ або коміт-повідомлення).
"""

CONTACTS = {
    "brand": "NYTKA",
    "legal_name": "ФОП Середюк Ірина Валентинівна",
    "tax_id": "2980511506",               # РНОКПП
    "phone": "+38 (066) 691-47-33",
    "phone_href": "+380666914733",
    "email": "nytkafilament@gmail.com",
    "telegram": "nytkastore",
    "instagram": "https://www.instagram.com/nytka.filament",
    "country": "Україна",
    "region": "Волинська обл.",
    "city": "Ковель",
    "street": "",                         # TODO: вулиця й номер будинку
    "postal_code": "",                    # TODO: поштовий індекс
    "hours": [("Пн–Пт", "9:00–18:00"), ("Сб", "10:00–15:00"), ("Нд", "вихідний")],
    "hours_schema": ["Mo-Fr 09:00-18:00", "Sa 10:00-15:00"],
    "since": 2026,
}


# ---------------------------------------------------------------------------
# ОРІЄНТОВНІ ТАРИФИ — перевіряйте з актуальними тарифами перевізників.
# tiers: [макс. вага кг, ціна грн]; cod: [фіксована частина грн, відсоток]
# ---------------------------------------------------------------------------
SHIPPING = {
    "np_branch": {"label": "Нова Пошта — відділення", "short": "Відділення НП",
                  "tiers": [[2, 80], [10, 120], [30, 180]], "cod": [20, 0.02], "days": [1, 2]},
    "np_locker": {"label": "Нова Пошта — поштомат", "short": "Поштомат НП",
                  "tiers": [[2, 80], [10, 120], [20, 150]], "cod": [20, 0.02], "days": [1, 2]},
    "np_courier": {"label": "Нова Пошта — кур'єр за адресою", "short": "Кур'єр НП",
                   "tiers": [[2, 125], [10, 170], [30, 240]], "cod": [20, 0.02], "days": [1, 2]},
    "up_branch": {"label": "Укрпошта — відділення", "short": "Укрпошта",
                  "tiers": [[2, 55], [10, 75], [30, 110]], "cod": [20, 0.02], "days": [2, 4]},
    "pickup": {"label": "Самовивіз — м. Ковель", "short": "Самовивіз", "pickup": True,
               "tiers": [[1000, 0]], "cod": [0, 0], "days": [0, 0]},
}
PACKAGING_KG = 0.3     # вага пакування на одну котушку
CUTOFF_HOUR = 17       # замовлення після цієї години відправляються наступного робочого дня
VOLUME_TIERS = [{"min": 10, "price": 900}]

# Реквізити для оплати переказом (показуються покупцю після оформлення замовлення)
PAYEE = {
    "name": "ФОП Середюк Ірина Валентинівна",
    "code": "2980511506",
    "bank": "АТ КБ «ПриватБанк»",
    "iban": "UA803052990000026006030823317",
    "vat": "без ПДВ",
}


def address_line(c=CONTACTS):
    parts = [c["country"], c["region"], f"м. {c['city']}"]
    if c["street"]:
        parts.append(c["street"])
    if c["postal_code"]:
        parts.append(c["postal_code"])
    return ", ".join(parts)


def hours_line(c=CONTACTS):
    return ", ".join(f"{d} {h}" for d, h in c["hours"])


FOOTER_CSS = """
.nfoot{border-top:1px solid rgba(255,255,255,.08);background:#050505;color:#A5A8B3;font-family:'Inter',sans-serif;font-size:14px;line-height:1.6;padding:40px 0 28px;margin-top:40px}
.nfoot .nf-wrap{max-width:1080px;margin:0 auto;padding:0 24px}
.nfoot .nf-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:28px 40px;margin-bottom:26px}
.nfoot h4{color:#fff;font-family:'Space Grotesk',sans-serif;font-size:15px;margin:0 0 10px}
.nfoot ul{list-style:none;margin:0;padding:0}
.nfoot li{margin:0 0 7px}
.nfoot a{color:#A5A8B3;text-decoration:none}
.nfoot a:hover{color:#fff}
.nfoot .nf-bottom{border-top:1px solid rgba(255,255,255,.08);padding-top:18px;font-size:13px}
"""


def footer_html(prefix, c=CONTACTS):
    """Футер з посиланнями на всі інформаційні сторінки. prefix — шлях до кореня ('', '../', '../../')."""
    p = prefix
    hours = "<br>".join(f"{d}: {h}" for d, h in c["hours"])
    return body_tracking_html() + f"""<!-- NYTKA FOOTER -->
<style>{FOOTER_CSS}</style>
<footer class="nfoot">
  <div class="nf-wrap">
    <div class="nf-cols">
      <div><h4>Каталог</h4><ul>
        <li><a href="{p}petg-filament/">PETG філамент</a></li>
        <li><a href="{p}pla-filament/">PLA філамент</a></li>
        <li><a href="{p}#catalog">Усі товари</a></li>
        <li><a href="{p}opt/">Опт і спецціни для ЗСУ</a></li>
        <li><a href="{p}blog/">Блог</a></li>
      </ul></div>
      <div><h4>Покупцям</h4><ul>
        <li><a href="{p}oplata-i-dostavka/">Оплата і доставка</a></li>
        <li><a href="{p}garantiya-ta-povernennya/">Гарантія, обмін і повернення</a></li>
        <li><a href="{p}cart/">Кошик</a></li>
        <li><a href="{p}umovy-prydbannya/">Умови придбання</a></li>
        <li><a href="{p}oferta/">Публічна оферта</a></li>
        <li><a href="{p}privacy-policy/">Політика конфіденційності</a></li>
      </ul></div>
      <div><h4>Компанія</h4><ul>
        <li><a href="{p}pro-nas/">Про нас</a></li>
        <li><a href="{p}kontakty/">Контакти</a></li>
        <li><a href="https://t.me/{c['telegram']}" target="_blank" rel="noopener">Telegram</a></li>
        <li><a href="{c['instagram']}" target="_blank" rel="noopener">Instagram</a></li>
      </ul></div>
      <div><h4>Контакти</h4><ul>
        <li><a href="tel:{c['phone_href']}">{c['phone']}</a></li>
        <li><a href="mailto:{c['email']}">{c['email']}</a></li>
        <li>м. {c['city']}, {c['region']}</li>
        <li>{hours}</li>
      </ul></div>
    </div>
    <div class="nf-bottom">© {c['since']} {c['brand']} — філамент для 3D-друку з доставкою по Україні. {c['legal_name']}, РНОКПП {c['tax_id']}.</div>
  </div>
</footer>
<!-- /NYTKA FOOTER -->"""


# ---------------------------------------------------------------------------
# Google Tag Manager / Google Analytics 4. Вкажіть ID, перезапустіть scripts/build-all.py.
# Якщо задано GTM_ID — підключається GTM (GA4 налаштовується всередині GTM).
# Якщо лише GA4_ID — підключається gtag.js напряму.
# Події електронної комерції (view_item, add_to_cart, begin_checkout, purchase)
# відправляються в dataLayer завжди, через window.nyTrack().
# ---------------------------------------------------------------------------
GTM_ID = ""      # напр. "GTM-ABC1234"
GA4_ID = ""      # напр. "G-ABCDEF1234"


def head_tracking_html():
    loader = ""
    if GTM_ID:
        loader = ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                  "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                  "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);"
                  f"}})(window,document,'script','dataLayer','{GTM_ID}');</script>\n")
    elif GA4_ID:
        loader = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>\n'
                  "<script>function gtag(){dataLayer.push(arguments);}gtag('js',new Date());"
                  f"gtag('config','{GA4_ID}');window.NY_GTAG=true;</script>\n")
    return f"""<!-- NYTKA ANALYTICS -->
<script>
window.dataLayer = window.dataLayer || [];
/* GA4 e-commerce: nyTrack('add_to_cart', {{currency:'UAH', value:950, items:[{{item_id:'FL-PETG-BLK', ...}}]}}) */
window.nyTrack = function(name, ecommerce){{
  try{{
    window.dataLayer.push({{ecommerce: null}});
    window.dataLayer.push({{event: name, ecommerce: ecommerce}});
    if(window.NY_GTAG && window.gtag) window.gtag('event', name, ecommerce);
  }}catch(e){{}}
}};
</script>
{loader}<!-- /NYTKA ANALYTICS -->
"""


def body_tracking_html():
    if not GTM_ID:
        return ""
    return (f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" '
            'style="display:none;visibility:hidden"></iframe></noscript>\n')
