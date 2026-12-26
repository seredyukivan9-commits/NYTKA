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
    return f"""<!-- NYTKA FOOTER -->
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
