#!/usr/bin/env python3
"""Генерує merchant-feed.xml для Google Merchant Center з Product JSON-LD у index.html.

Запуск з кореня репозиторію:  python3 scripts/build-merchant-feed.py
Запускайте після кожної зміни цін, наявності чи товарів у index.html.
"""
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import PAGES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.nytka.store"

# Параметри за типом матеріалу (префікс SKU)
TYPES = {
    "FL-PETG": {
        "material": "PETG",
        "weight": "3 kg",
        "title": "PETG філамент 1.75 мм 3 кг — {color} | NYTKA",
        "desc": "PETG пластик для 3D-принтера, котушка 3 кг, діаметр 1.75 мм, точність ±0.02 мм. "
                "Міцний, вологостійкий і стійкий до удару — для функціональних деталей, корпусів "
                "і виробів для вулиці. Колір: {color}. Відправка Новою Поштою в день замовлення.",
    },
    "FL-PLA": {
        "material": "PLA",
        "weight": "1 kg",
        "title": "{name} філамент 1 кг — {color} | NYTKA",
        "desc": "{name} пластик для 3D-принтера, котушка 1 кг, діаметр 1.75 мм. Легкий друк без "
                "деформацій і запаху, підходить для будь-якого FDM-принтера. Колір: {color}. "
                "Відправка Новою Поштою за 1-2 дні.",
    },
}


SKU_PAGES = {v["sku"]: v for v in PAGES.values()}


def products():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    found = []

    def walk(x):
        if isinstance(x, dict):
            if x.get("@type") == "Product":
                found.append(x)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        walk(json.loads(block))
    return found


def item_xml(p):
    sku = p["sku"]
    t = next(v for k, v in TYPES.items() if sku.startswith(k + "-"))
    # "PETG 1.75мм — Чорний" -> base "PETG", color "Чорний"
    base, _, color = p["name"].partition(" — ")
    base = base.replace("1.75мм", "").replace("3 кг", "").strip()
    offer = p["offers"]
    avail = "in_stock" if offer["availability"].endswith("InStock") else "out_of_stock"
    fields = {
        "g:id": sku,
        "g:title": t["title"].format(name=base, color=color),
        "g:description": t["desc"].format(name=base, color=color),
        "g:link": f'{SITE}/{SKU_PAGES[sku]["slug"]}',
        "g:image_link": p["image"],  # у JSON-LD вже фото без написів (-clean)
        "g:availability": avail,
        "g:price": f'{float(offer["price"]):.2f} {offer["priceCurrency"]}',
        "g:brand": p.get("brand", {}).get("name", "NYTKA"),
        "g:condition": "new",
        "g:identifier_exists": "no",
        "g:mpn": sku,
        "g:item_group_id": f'{sku.rsplit("-", 1)[0]}-{base.replace(" ", "").replace("+", "PLUS")}',
        "g:color": color,
        "g:material": t["material"],
        "g:product_type": f'3D-друк > Філамент > {t["material"]}',
        "g:shipping_weight": t["weight"],
    }
    rows = "\n".join(f"      <{k}>{escape(str(v))}</{k}>" for k, v in fields.items())
    return f"    <item>\n{rows}\n    </item>"


def main():
    items = "\n".join(item_xml(p) for p in products())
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
    out = ROOT / "merchant-feed.xml"
    out.write_text(xml, encoding="utf-8")
    print(f"Записано {out.name}: {items.count('<item>')} товарів")


if __name__ == "__main__":
    main()
