#!/usr/bin/env python3
"""Генерує окрему сторінку для кожного товару: /petg-filament/<колір>/, /pla-filament/<назва>/.

Ціни, стару ціну і наявність бере з масиву PRODUCTS в index.html,
опис і характеристики — зі scripts/catalog.py. Шапку, підвал, стилі та пікселі
копіює зі сторінки petg-filament/index.html, щоб вигляд був однаковий.

Запуск з кореня репозиторію:  python3 scripts/build-product-pages.py
Запускайте після кожної зміни цін чи наявності в index.html
(разом із scripts/build-merchant-feed.py).
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import MATERIALS, PAGES, SITE, clean_image  # noqa: E402
from sitedata import CUTOFF_HOUR, PACKAGING_KG, SHIPPING, footer_html  # noqa: E402

esc = html.escape


def load_products():
    """Розбирає масив PRODUCTS з index.html (JS-літерал з одинарними лапками)."""
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    block = re.search(r"const PRODUCTS = \[(.*?)\n\];", src, re.S).group(1)
    products = []
    for obj in re.findall(r"\{(.*?)\}", block):
        p = {}
        for key, sval, other in re.findall(r"(\w+):(?:'([^']*)'|([\w.]+))", obj):
            if sval or other == "":
                p[key] = sval
            elif other in ("true", "false"):
                p[key] = other == "true"
            else:
                p[key] = float(other) if "." in other else int(other)
        products.append(p)
    return products


def template_parts():
    src = (ROOT / "petg-filament" / "index.html").read_text(encoding="utf-8")
    pixels = re.search(r"<head>\n(.*?<!-- TikTok Pixel Code End -->\n)", src, re.S).group(1)
    style = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    header = re.search(r'<header class="site-head">.*?</header>', src, re.S).group(0)
    noscript = re.search(r"<noscript>.*?</noscript>", src, re.S).group(0)
    header = header.replace('href="../', 'href="../../').replace('src="../', 'src="../../')
    header = header.replace(' aria-current="page"', "")
    footer = footer_html("../../")
    return pixels, style, header, footer, noscript


EXTRA_CSS = """
.wide{max-width:1040px}
.pd{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:start;margin-top:4px}
.pd-photo{background:#000;border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;display:flex;align-items:center;justify-content:center;aspect-ratio:1/1}
.pd-photo img{display:block;max-width:100%;max-height:100%;width:auto;height:100%;object-fit:contain}
.pd h1{font-size:30px;margin-bottom:10px}
.pd-sku{font-size:13px;color:var(--text-mute);margin-bottom:16px}
.pd-price{display:flex;align-items:baseline;gap:12px;margin:6px 0 4px}
.pd-price .now{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:34px}
.pd-price .old{color:var(--text-mute);text-decoration:line-through;font-size:18px}
.pd-perkg{font-size:13px;color:var(--text-mute);margin-bottom:14px}
.pd .stock{display:inline-block;margin-bottom:18px}
.pd-label{font-size:13px;color:var(--text-mute);margin:6px 0 10px}
.swatches{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:22px}
.swatch{display:flex;align-items:center;gap:8px;padding:7px 12px 7px 8px;border:1px solid var(--border);border-radius:30px;color:#fff;font-size:14px;background:var(--card)}
.swatch i{width:20px;height:20px;border-radius:50%;border:1px solid rgba(255,255,255,.25);flex:none}
.swatch[aria-current]{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
.swatch.oos{opacity:.5}
.buy{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:10px}
.qty{display:flex;align-items:center;border:1px solid var(--border);border-radius:var(--radius-sm);background:var(--card)}
.qty button{background:none;border:0;color:#fff;font-size:20px;width:44px;height:48px;cursor:pointer}
.qty span{min-width:34px;text-align:center;font-weight:600}
button.btn{border:0;cursor:pointer;height:48px}
button.btn[disabled]{background:#2a2d38;color:var(--text-mute);cursor:not-allowed;filter:none}
.btn-ghost{background:transparent;border:1px solid var(--border);color:#fff}
.bulk{font-size:13px;color:#4ade80;margin-bottom:20px}
.added{display:none;background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.35);border-radius:var(--radius-sm);padding:12px 14px;margin-bottom:18px;font-size:14px}
.added.show{display:block}
.added a{font-weight:600}
.info{list-style:none;padding:0 !important;border-top:1px solid var(--border);margin-top:8px}
.info li{display:flex;gap:12px;padding:12px 0;border-bottom:1px solid var(--border);font-size:14px;color:#E5E5E5}
.info b{display:block;color:#fff;font-size:14px;margin-bottom:2px}
.info .ic{font-size:18px;line-height:1.4;flex:none}
.spec-table{width:100%;border-collapse:collapse;margin:10px 0 20px}
.spec-table td{padding:10px 0;border-bottom:1px solid var(--border);font-size:15px}
.spec-table td:first-child{color:var(--text-mute)}
.spec-table td:last-child{text-align:right}
.cart-link{position:relative}
@media(max-width:760px){.pd{grid-template-columns:1fr;gap:22px}.pd h1{font-size:25px}.pd-price .now{font-size:30px}}
"""


def stock_badge(p):
    return ('<span class="stock in">В наявності</span>' if p.get("inStock", True)
            else '<span class="stock out">Немає в наявності</span>')


def shipping_details(mat):
    """OfferShippingDetails: найдешевший спосіб доставки НП для однієї котушки (орієнтовний тариф)."""
    kg = mat["weight_g"] / 1000 + PACKAGING_KG
    s = SHIPPING["np_branch"]
    rate = next(price for max_kg, price in s["tiers"] if kg <= max_kg)
    return {
        "@type": "OfferShippingDetails",
        "shippingRate": {"@type": "MonetaryAmount", "value": rate, "currency": "UAH"},
        "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "UA"},
        "deliveryTime": {
            "@type": "ShippingDeliveryTime",
            "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"},
            "transitTime": {"@type": "QuantitativeValue", "minValue": s["days"][0], "maxValue": s["days"][1], "unitCode": "DAY"},
            "cutoffTime": f"{CUTOFF_HOUR:02d}:00:00+02:00",
            "businessDays": {"@type": "OpeningHoursSpecification",
                             "dayOfWeek": ["https://schema.org/" + d for d in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")]},
        },
    }


def product_jsonld(p, page, mat, url, image_url, title, description):
    offer = {
        "@type": "Offer",
        "url": url,
        "price": str(p["price"]),
        "priceCurrency": "UAH",
        "itemCondition": "https://schema.org/NewCondition",
        "availability": "https://schema.org/" + ("InStock" if p.get("inStock", True) else "OutOfStock"),
        "seller": {"@type": "Organization", "name": "NYTKA"},
        "shippingDetails": shipping_details(mat),
        **({"priceSpecification": [
            {"@type": "UnitPriceSpecification", "price": p["price"], "priceCurrency": "UAH"},
            {"@type": "UnitPriceSpecification", "priceType": "https://schema.org/StrikethroughPrice",
             "price": p["oldPrice"], "priceCurrency": "UAH"},
        ]} if p.get("oldPrice") else {}),
        "hasMerchantReturnPolicy": {
            "@type": "MerchantReturnPolicy",
            "applicableCountry": "UA",
            "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
            "merchantReturnDays": 14,
            "returnMethod": "https://schema.org/ReturnByMail",
            "returnFees": "https://schema.org/ReturnFeesCustomerResponsibility",
        },
    }
    product = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": title,
        "sku": page["sku"],
        "mpn": page["sku"],
        "image": [image_url],
        "description": description,
        "brand": {"@type": "Brand", "name": "NYTKA"},
        "color": page["color"],
        "material": p["cat"],
        "weight": {"@type": "QuantitativeValue", "value": mat["weight_g"], "unitCode": "GRM"},
        "offers": offer,
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Головна", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": mat["category_name"],
             "item": f"{SITE}/{mat['category_url']}"},
            {"@type": "ListItem", "position": 3, "name": title, "item": url},
        ],
    }
    dump = lambda d: json.dumps(d, ensure_ascii=False, indent=1)  # noqa: E731
    return (f'<script type="application/ld+json">\n{dump(product)}\n</script>\n'
            f'<script type="application/ld+json">\n{dump(crumbs)}\n</script>')


def build_page(p, siblings, parts):
    pixels, style, header, footer, noscript = parts
    page = PAGES[p["id"]]
    mat = MATERIALS[p["cat"]]
    in_stock = p.get("inStock", True)
    url = f"{SITE}/{page['slug']}"
    img = clean_image(p["img"])
    image_url = f"{SITE}/{img}"
    # "PETG 1.75мм — Чорний" -> "PETG"; "PLA Silk 1.75мм — Золотий" -> "PLA Silk"
    base = p["name"].split(" — ")[0].replace("1.75мм", "").strip()
    title = f"{base} філамент 1.75 мм {mat['weight']} — {page['color']}"
    meta_desc = (f"{title} для 3D-принтера — {p['price']} грн. Точність ±0.02 мм. "
                 + ("В наявності, відправка в день замовлення Новою Поштою."
                    if in_stock else "Тимчасово немає в наявності — дізнайтеся про надходження."))
    description = page["intro"] + " " + " ".join(mat["about"])
    per_kg = round(p["price"] / (mat["weight_g"] / 1000))

    swatches = "\n".join(
        f'      <a class="swatch{"" if s.get("inStock", True) else " oos"}" href="../../{PAGES[s["id"]]["slug"]}"'
        f'{" aria-current=\"page\"" if s["id"] == p["id"] else ""}'
        f' title="{esc(PAGES[s["id"]]["color"])}{"" if s.get("inStock", True) else " — немає в наявності"}">'
        f'<i style="background:{s["grad"]}"></i>{esc(PAGES[s["id"]]["color"])}</a>'
        for s in siblings)

    if in_stock:
        buy = f"""    <div class="buy">
      <div class="qty"><button type="button" id="dec" aria-label="Зменшити кількість">−</button><span id="qty">1</span><button type="button" id="inc" aria-label="Збільшити кількість">+</button></div>
      <button type="button" class="btn" id="addBtn">Додати в кошик</button>
    </div>
    <div class="bulk">Від 10 шт — 900 грн/шт</div>
    <div class="added" id="added" role="status">✓ Додано в кошик. <a href="../../cart/">Оформити замовлення →</a></div>"""
    else:
        buy = """    <div class="buy">
      <button type="button" class="btn" disabled>Немає в наявності</button>
      <a class="btn btn-ghost" href="https://t.me/nytkastore" target="_blank" rel="noopener">Дізнатися про надходження</a>
    </div>"""

    specs = [("Колір", page["color"])] + mat["specs"]
    spec_rows = "\n".join(f"    <tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in specs)
    about = "\n".join(f"  <p>{esc(t)}</p>" for t in mat["about"])
    old = f'<span class="old">{p["oldPrice"]} грн</span>' if p.get("oldPrice") else ""

    cart_item = {k: p[k] for k in ("id", "name", "price", "meta", "grad", "img", "cat") if k in p}
    sku = page["sku"]  # = g:id у merchant-feed.xml
    js = f"""<script>
(function(){{
  var P = {json.dumps(cart_item, ensure_ascii=False)};
  var ev = {{content_ids:[P.id], content_type:'product', content_name:P.name, value:P.price, currency:'UAH'}};
  if(window.fbq) fbq('track','ViewContent', ev);
  function gaItem(qty){{ return {{item_id:'{sku}', item_name:P.name, item_brand:'NYTKA', item_category:P.cat, price:P.price, quantity:qty}}; }}
  if(window.nyTrack) nyTrack('view_item', {{currency:'UAH', value:P.price, items:[gaItem(1)]}});
  if(window.ttq) ttq.track('ViewContent', {{contents:[{{content_id:P.id, content_type:'product', content_name:P.name}}], value:P.price, currency:'UAH'}});
  function getCart(){{ try{{ return JSON.parse(localStorage.getItem('nytka_cart')) || []; }}catch(e){{ return []; }} }}
  function showCount(){{
    var n = getCart().reduce(function(s,i){{ return s + (i.qty||0); }}, 0);
    var el = document.getElementById('cartCount'); if(el) el.textContent = n ? ' · ' + n : '';
  }}
  showCount();
  var q = 1, qEl = document.getElementById('qty');
  if(!qEl) return;
  document.getElementById('dec').onclick = function(){{ q = Math.max(1, q-1); qEl.textContent = q; }};
  document.getElementById('inc').onclick = function(){{ q = Math.min(99, q+1); qEl.textContent = q; }};
  document.getElementById('addBtn').onclick = function(){{
    var cart = getCart(), item = cart.find(function(i){{ return i.id === P.id; }});
    if(item) item.qty += q; else cart.push(Object.assign({{}}, P, {{qty:q}}));
    try{{ localStorage.setItem('nytka_cart', JSON.stringify(cart)); }}catch(e){{}}
    showCount();
    document.getElementById('added').classList.add('show');
    if(window.fbq) fbq('track','AddToCart', {{content_ids:[P.id], content_name:P.name, content_type:'product', contents:[{{id:P.id, quantity:q}}], value:P.price*q, currency:'UAH'}});
    if(window.nyTrack) nyTrack('add_to_cart', {{currency:'UAH', value:P.price*q, items:[gaItem(q)]}});
    if(window.ttq) ttq.track('AddToCart', {{contents:[{{content_id:P.id, content_type:'product', content_name:P.name}}], value:P.price*q, currency:'UAH'}});
  }};
}})();
</script>"""

    header = header.replace(
        '<a href="../../#catalog" class="btn">Каталог</a>',
        '<a href="../../cart/" class="btn cart-link">Кошик<span id="cartCount"></span></a>')

    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
{pixels}
<link rel="icon" type="image/svg+xml" href="../../images/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="../../images/favicon-32.png">
<link rel="apple-touch-icon" href="../../images/favicon-192.png">

<title>{esc(title)} — купити, {p['price']} грн | NYTKA</title>
<meta name="description" content="{esc(meta_desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">

<meta property="og:type" content="product">
<meta property="og:locale" content="uk_UA">
<meta property="og:site_name" content="NYTKA">
<meta property="og:title" content="{esc(title)} — {p['price']} грн">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image_url}">
<meta property="product:price:amount" content="{p['price']}">
<meta property="product:price:currency" content="UAH">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">

{product_jsonld(p, page, mat, url, image_url, title, description)}

<style>{style}{EXTRA_CSS}</style>
</head>
<body>
{noscript}

{header}

<div class="container wide">
  <nav class="crumbs" aria-label="Хлібні крихти">
    <a href="../../">Головна</a> / <a href="../../{mat['category_url']}">{esc(mat['category_name'])}</a> / {esc(page['color'])}
  </nav>
</div>

<main class="container wide">
  <div class="pd">
    <div class="pd-photo"><img src="../../{img}" alt="{esc(title)}, котушка NYTKA" loading="eager"></div>
    <div>
      <h1>{esc(title)}</h1>
      <div class="pd-sku">Артикул: {page['sku']} · Бренд: NYTKA</div>
      <div class="pd-price"><span class="now">{p['price']} грн</span>{old}</div>
      <div class="pd-perkg">≈{per_kg} грн за 1 кг</div>
      {stock_badge(p)}
      <div class="pd-label">Колір:</div>
      <div class="swatches">
{swatches}
      </div>
{buy}
      <ul class="info">
        <li><span class="ic">🚚</span><div><b>Доставка</b>Нова Пошта (відділення, поштомат, кур'єр) або Укрпошта по всій Україні, самовивіз у Ковелі. Відправка в день замовлення (у робочі дні до 17:00), доставка 1–2 дні. Вартість — за тарифами перевізника. <a href="../../oplata-i-dostavka/">Докладніше</a></div></li>
        <li><span class="ic">💳</span><div><b>Оплата</b>Накладений платіж при отриманні або оплата за реквізитами (IBAN) — реквізити й сума з’являться одразу після оформлення замовлення.</div></li>
        <li><span class="ic">↩️</span><div><b>Гарантія та повернення</b>Повернення протягом 14 днів згідно із Законом «Про захист прав споживачів». У разі браку — напишіть нам у <a href="https://t.me/nytkastore" target="_blank" rel="noopener">Telegram</a>, вирішимо питання. <a href="../../garantiya-ta-povernennya/">Умови гарантії</a></div></li>
      </ul>
    </div>
  </div>

  <h2>Опис</h2>
  <p>{esc(page['intro'])}</p>
{about}
  <p>{esc(mat['tips'])}</p>

  <h2>Характеристики</h2>
  <table class="spec-table">
{spec_rows}
  </table>

  <p><a href="../../{mat['category_url']}">← Усі кольори {esc(mat['category_name'])}</a></p>
</main>

{footer}
{js}
</body>
</html>
"""


def main():
    products = load_products()
    parts = template_parts()
    built = []
    for p in products:
        if p["id"] not in PAGES:
            print(f"! немає даних у catalog.py для {p['id']} — сторінку пропущено")
            continue
        siblings = [s for s in products if s["cat"] == p["cat"] and s["id"] in PAGES]
        out = ROOT / PAGES[p["id"]]["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_page(p, siblings, parts), encoding="utf-8")
        built.append(PAGES[p["id"]]["slug"])
    print(f"Створено {len(built)} сторінок:")
    for s in built:
        print("  /" + s)


if __name__ == "__main__":
    main()
