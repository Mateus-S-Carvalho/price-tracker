"""Run with: python test_track.py  (works offline: uses a saved snippet of the page)"""
import track

HTML = """
<article class="product_pod">
  <p class="star-rating Three"></p>
  <h3><a href="a.html" title="A Light in the Attic">A Light in the ...</a></h3>
  <p class="price_color">£51.77</p>
  <p class="instock availability"><i class="icon-ok"></i>
    In stock
  </p>
</article>
<article class="product_pod">
  <p class="star-rating One"></p>
  <h3><a href="b.html" title="Tipping the Velvet">Tipping the Velvet</a></h3>
  <p class="price_color">£53.74</p>
  <p class="instock availability"><i class="icon-ok"></i> In stock </p>
</article>
"""

books = track.parse_page(HTML)
assert books == [
    {"rating": 3, "title": "A Light in the Attic", "price": 51.77, "availability": "In stock"},
    {"rating": 1, "title": "Tipping the Velvet", "price": 53.74, "availability": "In stock"},
]

old = [{"title": "A Light in the Attic", "price": "50.00"}]  # as read back from a CSV
changes = track.compare(old, books)
assert len(changes) == 2
assert "50.00 -> 51.77 (+1.77)" in changes[0]
assert changes[1].startswith("NEW") and "Tipping the Velvet" in changes[1]
assert track.compare(books, books) == []
print("All tests passed")
