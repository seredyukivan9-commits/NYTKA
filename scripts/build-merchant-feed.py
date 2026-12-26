#!/usr/bin/env python3
"""Генерує merchant-feed.xml (RSS 2.0, специфікація Google Merchant Center).

Джерела: ціни, стара ціна, наявність — масив PRODUCTS в index.html;
назви, описи, адреси сторінок, SKU — scripts/catalog.py (ті самі, що на сторінках товарів).
Постійна адреса фіду: https://www.nytka.store/merchant-feed.xml

Запуск з кореня репозиторію:  python3 scripts/build-merchant-feed.py
(автоматично запускається з scripts/build-all.py і в GitHub Actions)
"""
import importlib.util
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catalog import MATERIALS, PAGES, SITE, clean_image  # noqa: E402

_spec = importlib.util.spec_from_file_location("bpp", HERE / "build-product-pages.py")
bpp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bpp)


def money(v):
    return f"{float(v):.2f} UAH"


def item_xml(p):
    page = PAGES[p["id"]]
    mat = MATERIALS[p["cat"]]
    base = p["name"].split(" — ")[0].replace("1.75мм", "").strip()
    title = f"{base} філамент 1.75 мм {mat['weight']} — {page['color']} | NYTKA"
    description = page["intro"] + " " + " ".join(mat["about"])
    in_stock = p.get("inStock", True)
    fields = [
        ("g:id", page["sku"]),
        ("g:title", title),
        ("g:description", description),
        ("g:link", f"{SITE}/{page['slug']}"),
        ("g:image_link", f"{SITE}/{clean_image(p['img'])}"),
        # additional_image_link: додамо, коли з'являться реальні фото без рекламних написів
        ("g:availability", "in_stock" if in_stock else "out_of_stock"),
    ]
    if p.get("oldPrice") and p["oldPrice"] > p["price"]:
        fields += [("g:price", money(p["oldPrice"])), ("g:sale_price", money(p["price"]))]
    else:
        fields += [("g:price", money(p["price"]))]
    fields += [
        ("g:condition", "new"),
        ("g:brand", "NYTKA"),
        ("g:mpn", page["sku"]),
        ("g:identifier_exists", "no"),
        ("g:product_type", f"Філамент для 3D-друку > {mat['category_name']}"),
        ("g:item_group_id", f"NYTKA-{base.replace(' ', '-').replace('+', 'PLUS')}"),
        ("g:color", page["color"]),
        ("g:material", p["cat"]),
        ("g:shipping_weight", f"{mat['weight_g'] / 1000 + 0.3:.1f} kg"),
    ]
    rows = "\n".join(f"      <{k}>{escape(str(v))}</{k}>" for k, v in fields)
    return f"    <item>\n{rows}\n    </item>"


def main():
    products = [p for p in bpp.load_products() if p["id"] in PAGES]
    items = "\n".join(item_xml(p) for p in products)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">
  <channel>
    <title>NYTKA — філамент для 3D-друку</title>
    <link>{SITE}/</link>
    <description>Фід товарів NYTKA для Google Merchant Center</description>
{items}
  </channel>
</rss>
"""
    (ROOT / "merchant-feed.xml").write_text(xml, encoding="utf-8")
    print(f"Записано merchant-feed.xml: {len(products)} товарів")


if __name__ == "__main__":
    main()
