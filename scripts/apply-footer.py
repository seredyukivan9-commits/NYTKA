#!/usr/bin/env python3
"""Ставить спільний футер (scripts/sitedata.py) на сторінки, написані вручну.

Згенеровані сторінки (товари, кошик, інформаційні) отримують футер від своїх генераторів.
Скрипт ідемпотентний: замінює блок між <!-- NYTKA FOOTER --> і <!-- /NYTKA FOOTER -->
або, при першому запуску, старий тег <footer>…</footer>.

Запуск з кореня репозиторію:  python3 scripts/apply-footer.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitedata import footer_html  # noqa: E402

PAGES = [
    "blog/index.html", "blog/petg-vs-pla/index.html", "blog/yak-zberigaty-filament/index.html",
    "blog/filament-ne-drukuetsya/index.html", "oferta/index.html", "opt/index.html",
    "petg-filament/index.html", "pla-filament/index.html",
]

for rel in PAGES:
    f = ROOT / rel
    s = f.read_text(encoding="utf-8")
    prefix = "../" * (rel.count("/"))
    new = footer_html(prefix)
    if "<!-- NYTKA FOOTER -->" in s:
        s = re.sub(r"<!-- NYTKA FOOTER -->.*?<!-- /NYTKA FOOTER -->", lambda m: new, s, flags=re.S)
    else:
        s, n = re.subn(r"<footer\b.*?</footer>", lambda m: new, s, count=1, flags=re.S)
        assert n == 1, f"footer not found in {rel}"
    f.write_text(s, encoding="utf-8")
    print("footer ->", rel)
