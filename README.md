# Price Tracker

Collects product data from a website into a dated CSV report and tells you what changed
since the last run: new products and price changes.

![before and after](preview.png)

## The problem

Watching competitor or supplier prices by hand means opening dozens of pages every week.
This script does it in under a minute and keeps a history you can open in Excel.

## Run it (2 commands)

```
python track.py          # scrapes the first 3 pages (60 books) -> reports/report-<date>.csv
python track.py 5        # same, with 5 pages. Run it again later to see the changes.
```

Requires Python 3 only (standard library, no installs; `requirements.txt` is only for `make_preview.py`). The demo site,
[books.toscrape.com](https://books.toscrape.com), is made for scraping practice.

## Sample output

`reports/report-2026-12-02.csv`:

| title                 | price | rating | availability |
|-----------------------|-------|--------|--------------|
| A Light in the Attic  | 51.77 | 3      | In stock     |
| Tipping the Velvet    | 53.74 | 1      | In stock     |
| Soumission            | 50.10 | 1      | In stock     |

`reports/changes-2026-12-02.txt` (made by comparing with the previous report; it appears from the second run on):

```
Changes since report-2026-12-01.csv: 4
PRICE    A Light in the Attic: 49.99 -> 51.77 (+1.78)
PRICE    Sharp Objects: 20.00 -> 47.82 (+27.82)
NEW      The Past Never Ends (56.50)
NEW      The Natural History of Us (The Fine Art of Pretending #2) (45.22)
```

(The "previous" report in this example was edited by hand to show what a change looks like.)

## Polite by design

One request per second, a plain `price-tracker-demo/1.0` User-Agent, a 15 second timeout,
and a clear message if you are offline. Before scraping a real site I check its terms and
`robots.txt`.

## Limits

Tested on one practice site. Sites that need a login or run JavaScript to show prices will not work as is.

## Adapting it to your site

I change the page address and the few lines in `BookParser` that read the title, price and
other fields for your products. I can add more fields (SKU, stock count, seller), email or
Slack alerts when a price drops, a daily schedule, and Excel or Google Sheets output.
Sites that need a login or load their data with JavaScript need a different approach, and
I will tell you that upfront.

Check that the code works: `python test_track.py` (works offline).
