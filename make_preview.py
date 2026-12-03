"""Build preview.png: raw page HTML (before) next to the CSV table and detected changes (after).

Usage: python make_preview.py [folder_with_reports]   (default: reports/)
"""
import csv
import sys
from pathlib import Path

import pymupdf

here = Path(__file__).parent
reports = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "reports"
latest = sorted(reports.glob("report-*.csv"))[-1]
rows = list(csv.DictReader(open(latest, encoding="utf-8")))[:6]
changes = sorted(reports.glob("changes-*.txt"))
change_lines = changes[-1].read_text(encoding="utf-8").splitlines()[:5] if changes else []

doc = pymupdf.open()
page = doc.new_page(width=1100, height=520)
page.draw_rect(page.rect, color=None, fill=(0.97, 0.97, 0.98))

page.insert_text((30, 40), "BEFORE: a web page (raw HTML)", fontname="hebo", fontsize=16)
page.draw_rect(pymupdf.Rect(28, 58, 440, 498), color=(0.7, 0.7, 0.7), fill=(1, 1, 1))
y = 80
for row in rows[:3]:
    for line in ['<article class="product_pod">', f'  <p class="star-rating {row["rating"]}">',
                 f'  <a title="{row["title"][:26]}">', f'  <p class="price_color">£{row["price"]}</p>',
                 f'  <p class="availability">{row["availability"]}</p>', "</article>", ""]:
        page.insert_text((40, y), line, fontname="cour", fontsize=8.5, color=(0.25, 0.25, 0.5))
        y += 13
page.insert_text((40, y + 6), "... 60 books like this ...", fontname="helv", fontsize=9)

page.insert_text((470, 270), "->", fontname="hebo", fontsize=36, color=(0.15, 0.4, 0.9))

page.insert_text((530, 40), "AFTER: a CSV report + what changed", fontname="hebo", fontsize=16)
columns = [("title", 250), ("price", 45), ("rating", 40), ("availability", 70)]
y = 90
x = 530
for name, width in columns:
    page.insert_text((x, y), name, fontname="hebo", fontsize=8)
    x += width + 8
for row in rows:
    y += 24
    x = 530
    for name, width in columns:
        page.insert_text((x, y), row[name][:46], fontname="helv", fontsize=8)
        x += width + 8
y += 50
for line in change_lines:
    page.insert_text((530, y), line[:80], fontname="cour", fontsize=8, color=(0.7, 0, 0))
    y += 15

page.get_pixmap(dpi=150).save(here / "preview.png")
print("Wrote preview.png")
