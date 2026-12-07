import pytest

from openfeed.extract import extract_articles
from openfeed.storage import Store
from ops.repair_legacy_recipes import REPAIRS, apply_repairs


CHINA_SEARCH = "63f21928026673f1b555b625b882"
FULLERTON = "5667928b6c41735f365c5d6d946b"


def test_repair_is_idempotent_and_preserves_identity_history_and_schedule(tmp_path):
    store = Store(str(tmp_path / "openfeed.sqlite3"))
    original = {
        "mode": "css",
        "fetch_mode": "http",
        "content_type": "articles",
        "complete_inventory": False,
        "wait_selector": "",
        "item_selector": "main article.category-fullerton-insights",
        "global_pattern": "",
        "next_selector": "",
        "max_pages": 1,
        "min_items": 1,
        "min_dated_pct": 0,
        "fields": {
            "title": "h2 a,h3 a,.entry-title",
            "link": "h2 a,h3 a@href",
            "date": "time,.fl-post-feed-date",
            "summary": ".fl-post-excerpt",
        },
    }
    url = "https://www.fullertonfund.com/investment-insights/"
    try:
        source = store.create({"id": FULLERTON, "title": "Fullerton", "source_url": url, "recipe": original})
        store.create({
            "id": CHINA_SEARCH, "title": "Separately edited source",
            "source_url": "https://www.capitaleconomics.com/search?s=&f%5B0%5D=product%3A1800",
            "recipe": {"item_selector": "a.updated-by-owner"},
        })
        store.finish(source, [{"title": "Old item", "url": url + "old"}], None, 1)
        before = store.get(FULLERTON)
        items = store.entries(FULLERTON, 100)
        assert apply_repairs(store) == [FULLERTON]
        after = store.get(FULLERTON)
        for field in ("id", "source_url", "status", "next_run", "schedule_phase_seconds", "last_success"):
            assert after[field] == before[field]
        assert store.entries(FULLERTON, 100) == items
        assert after["recipe"]["fetch_mode"] == "http"
        assert after["recipe_revision"] == before["recipe_revision"] + 1
        assert store.get(CHINA_SEARCH)["recipe"]["item_selector"] == "a.updated-by-owner"
        assert apply_repairs(store) == []
        assert store.get(FULLERTON) == after
    finally:
        store.close()


def test_search_cards_require_original_china_filter():
    _, repair = REPAIRS[CHINA_SEARCH]
    html = """
    <main><div class="search-view">
      <a class="listing-compact-item" href="/publications/china-economics-weekly/abc">
        <h3>China market update</h3><time datetime="2026-12-04T12:00:17Z"></time>
        <p class="listing-compact-item__excerpt">Research summary</p>
      </a>
      <a aria-current="page" href="?s=&amp;f%5B0%5D=product%3A1800&amp;page=0">1</a>
    </div></main>
    """
    url = "https://www.capitaleconomics.com/search?s=&f%5B0%5D=product%3A1800"
    items, _ = extract_articles(html, url, repair)
    assert items == [{
        "title": "China market update",
        "url": "https://www.capitaleconomics.com/publications/china-economics-weekly/abc",
        "published_at": "2026-12-04T12:00:17+00:00",
        "summary": "Research summary",
    }]
    with pytest.raises(ValueError, match="Required source marker missing"):
        extract_articles(html.replace("product%3A1800", "product%3A1801"), url, repair)
