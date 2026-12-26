#!/usr/bin/env python3
"""Оновлює спільні блоки на сторінках, написаних вручну:
  * блок аналітики в <head> (dataLayer, nyTrack, GTM/GA4 — scripts/sitedata.py);
  * спільний футер (крім головної, де свій футер).

Згенеровані сторінки (товари, кошик, інформаційні) отримують ці блоки від генераторів:
блок аналітики потрапляє туди з <head> сторінки petg-filament/index.html.
Скрипт ідемпотентний — блоки замінюються між маркерами.

Запуск з кореня репозиторію:  python3 scripts/apply-common.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitedata import footer_html, head_tracking_html  # noqa: E402

FOOTER_PAGES = [
    "blog/index.html", "blog/petg-vs-pla/index.html", "blog/yak-zberigaty-filament/index.html",
    "blog/filament-ne-drukuetsya/index.html", "oferta/index.html", "opt/index.html",
    "petg-filament/index.html", "pla-filament/index.html",
]
HEAD_PAGES = ["index.html"] + FOOTER_PAGES


def set_head(s):
    block = head_tracking_html()
    if "<!-- NYTKA ANALYTICS -->" in s:
        return re.sub(r"<!-- NYTKA ANALYTICS -->.*?<!-- /NYTKA ANALYTICS -->\n", lambda m: block, s, flags=re.S)
    assert s.count("<head>\n") == 1
    return s.replace("<head>\n", "<head>\n" + block, 1)


def set_footer(s, prefix, rel):
    new = footer_html(prefix)
    if "<!-- NYTKA FOOTER -->" in s:
        # разом із можливим GTM noscript перед маркером
        return re.sub(r"(<noscript><iframe src=\"https://www.googletagmanager.com/ns.html[^\n]*\n)?<!-- NYTKA FOOTER -->.*?<!-- /NYTKA FOOTER -->",
                      lambda m: new, s, flags=re.S)
    s, n = re.subn(r"<footer\b.*?</footer>", lambda m: new, s, count=1, flags=re.S)
    assert n == 1, f"footer not found in {rel}"
    return s


for rel in HEAD_PAGES:
    f = ROOT / rel
    s = set_head(f.read_text(encoding="utf-8"))
    if rel in FOOTER_PAGES:
        s = set_footer(s, "../" * rel.count("/"), rel)
    f.write_text(s, encoding="utf-8")
    print("common blocks ->", rel)
