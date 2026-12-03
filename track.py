"""Scrape book prices from books.toscrape.com (a practice site) and report what changed.

Usage: python track.py [pages]      (default: 3 pages, 20 books each)
Writes reports/report-YYYY-MM-DD.csv and, if an older report exists,
reports/changes-YYYY-MM-DD.txt with new books and price changes.
"""
import csv
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

URL = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {"User-Agent": "price-tracker-demo/1.0"}
REPORTS = Path(__file__).parent / "reports"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BookParser(HTMLParser):
    """Collects title, price, rating and availability of every book on a page."""

    def __init__(self):
        super().__init__()
        self.books = []
        self.field = None  # the field whose text we expect next

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        css = attrs.get("class", "")
        if tag == "article" and "product_pod" in css:
            self.books.append({})
        elif not self.books:
            return
        elif tag == "p" and css.startswith("star-rating"):
            self.books[-1]["rating"] = RATINGS[css.split()[1]]
        elif tag == "a" and "title" in attrs:
            self.books[-1]["title"] = attrs["title"]
        elif tag == "p" and "price_color" in css:
            self.field = "price"
        elif tag == "p" and "availability" in css:
            self.field = "availability"

    def handle_data(self, data):
        if self.field and data.strip():
            self.books[-1][self.field] = data.strip()
            self.field = None


def parse_page(html):
    parser = BookParser()
    parser.feed(html)
    for book in parser.books:
        book["price"] = float(re.search(r"[\d.]+", book["price"]).group())
    return parser.books


def fetch(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=15) as response:
        return response.read().decode("utf-8")


def scrape(pages):
    books = []
    for number in range(1, pages + 1):
        if number > 1:
            time.sleep(1)  # be polite: one request per second
        books += parse_page(fetch(URL.format(number)))
        print(f"page {number}/{pages}: {len(books)} books so far")
    return books


def compare(old, new):
    """Return human-readable lines: new books and price changes (matched by title)."""
    old_by_title = {row["title"]: float(row["price"]) for row in old}
    lines = []
    for row in new:
        before, now = old_by_title.get(row["title"]), float(row["price"])
        if before is None:
            lines.append(f"NEW      {row['title']} ({now:.2f})")
        elif before != now:
            lines.append(f"PRICE    {row['title']}: {before:.2f} -> {now:.2f} ({now - before:+.2f})")
    return lines


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    REPORTS.mkdir(exist_ok=True)
    today = REPORTS / f"report-{date.today()}.csv"
    # Latest report from an earlier day (file names sort by date).
    older = sorted(p for p in REPORTS.glob("report-*.csv") if p.name < today.name)

    try:
        books = scrape(pages)
    except (urllib.error.URLError, TimeoutError) as error:
        sys.exit(f"Could not reach books.toscrape.com ({error}). Check your internet connection.")

    with open(today, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "availability"])
        writer.writeheader()
        writer.writerows(books)
    print(f"Saved {len(books)} books to {today}")

    if not older:
        print("No previous report yet: run again tomorrow to see changes.")
        return
    changes = compare(read_csv(older[-1]), books)
    report = REPORTS / f"changes-{date.today()}.txt"
    header = f"Changes since {older[-1].name}: {len(changes)}"
    report.write_text("\n".join([header] + changes) + "\n", encoding="utf-8")
    print("\n".join([header] + changes))


if __name__ == "__main__":
    main()
