#!/usr/bin/env python3
"""Перебудовує все, що генерується з даних сайту, в правильному порядку:

  1. спільні блоки (аналітика, футер) на сторінках, написаних вручну;
  2. сторінки товарів (ціни й наявність — з масиву PRODUCTS в index.html);
  3. кошик і сторінка підтвердження;
  4. інформаційні сторінки;
  5. фід Google Merchant Center (merchant-feed.xml);
  6. sitemap.xml.

Запуск з кореня репозиторію:  python3 scripts/build-all.py
Автоматично запускається GitHub Actions (.github/workflows/build.yml) після кожного push у main.
"""
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
SITE = "https://www.nytka.store"
STEPS = ["apply-common.py", "build-product-pages.py", "build-checkout-pages.py",
         "build-info-pages.py", "build-merchant-feed.py"]
NOINDEX = {"cart/", "zamovlennya/"}


def run(script):
    print(f"== {script}")
    subprocess.run([sys.executable, str(HERE / script)], cwd=ROOT, check=True)


def lastmod(rel):
    """Дата останнього коміту файлу; для змінених і нових файлів — сьогодні."""
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
        if not dirty:
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
            if d:
                return d
    except FileNotFoundError:
        pass
    return date.today().isoformat()


def priority(path):
    if path == "":
        return "1.0", "weekly"
    if path in ("petg-filament/", "pla-filament/"):
        return "0.8", "weekly"
    if path.count("/") == 2 and path.split("/")[0] in ("petg-filament", "pla-filament"):
        return "0.9", "weekly"
    if path.startswith("blog/"):
        return "0.6", "monthly"
    return "0.5", "monthly"


def build_sitemap():
    pages = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("index.html")
                   if not any(part.startswith((".", "_")) or part in ("node_modules", "scripts") for part in p.relative_to(ROOT).parts))
    urls = []
    for rel in pages:
        path = rel[: -len("index.html")]
        if path in NOINDEX:
            continue
        pr, freq = priority(path)
        urls.append(f"  <url>\n    <loc>{SITE}/{path}</loc>\n    <lastmod>{lastmod(rel)}</lastmod>\n"
                    f"    <changefreq>{freq}</changefreq>\n    <priority>{pr}</priority>\n  </url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + "\n".join(urls) + "\n</urlset>\n")
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    print(f"== sitemap.xml: {len(urls)} сторінок")


if __name__ == "__main__":
    for step in STEPS:
        run(step)
    build_sitemap()
