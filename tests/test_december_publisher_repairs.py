from openfeed.extract import canonical_link, extract_articles
from openfeed.storage import Store
from ops.repair_legacy_recipes import PUBLISHER_REPAIRS


def test_julius_baer_uses_day_before_month():
    recipe = {
        **PUBLISHER_REPAIRS["1c7ede2f7e826f14252ad4414976"][2],
        "item_selector": "jb-article-card",
        "fields": {"title": ":scope@articletitle", "link": "a@href",
                   "date": ":scope@teasermeta::json.date"},
    }
    html = """
    <jb-article-card articletitle="December article" teasermeta='{"date":"07.12.2026"}'>
      <a href="/december">Read more</a>
    </jb-article-card>
    <jb-article-card articletitle="Invalid date" teasermeta='{"date":"31.02.2026"}'>
      <a href="/invalid">Read more</a>
    </jb-article-card>
    """
    items, _ = extract_articles(html, "https://www.juliusbaer.com/en/insights/", recipe)
    assert [item["published_at"] for item in items] == ["2026-12-07T00:00:00+00:00", None]


def test_merrill_tile_suffix_is_removed_only_on_its_article_route():
    base = "https://www.ml.com/financial-research-and-insights/todays-markets.html"
    raw = "/content/ml/en/articles/report.html\\#financial-research-and-insights"
    assert canonical_link(raw, base) == "https://www.ml.com/content/ml/en/articles/report.html"
    assert canonical_link(raw, "https://example.org/").endswith("report.html\\")


def test_relocated_item_keeps_guid_and_first_seen_across_refreshes(tmp_path):
    store = Store(str(tmp_path / "state.sqlite3"))
    feed = store.create({"title": "Publications", "source_url": "https://example.org/list"})
    original = {"url": "https://example.org/old", "title": "A publication"}
    assert store.finish(feed, [original], None, 0)["inserted"] == 1
    before = store.item_lifecycle(feed["id"])[0]
    replacement = {"url": "https://example.org/new", "title": "A publication"}
    repaired = store.update(feed["id"], {"recipe": {"mode": "css"}}, preserve_schedule=True,
                            item_url_updates=[(before["guid"], replacement["url"])])
    for _ in range(2):
        assert store.finish(repaired, [replacement], None, 0)["inserted"] == 0
    after, = store.item_lifecycle(feed["id"])
    assert after["guid"] == before["guid"]
    assert after["first_seen_at"] == before["first_seen_at"]
    assert after["url"] == replacement["url"]
