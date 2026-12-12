import json

import pytest

from openfeed.extract import extract_articles
from ops.repair_legacy_recipes import DEC12_REPAIRS


def test_hbr_current_and_archived_series_without_navigation():
    recipe = DEC12_REPAIRS["b107d4252ea0aa97e2da71ff1ed0"][1]
    html = """<h1>The Big Idea</h1>
    <h2><a href="/2025/02/sabbaticals">Featured publication</a></h2>
    <h2>Previous Big Idea series</h2>
    <ul><li><h3><a href="/2024/09/work">Earlier publication</a></h3></li>
    <li><h3><a href="/topic/leadership">Topic</a></h3></li></ul>"""
    items, _ = extract_articles(html, "https://hbr.org/big-ideas", recipe)
    assert [x["title"] for x in items] == ["Featured publication", "Earlier publication"]
    with pytest.raises(ValueError, match="marker"):
        extract_articles(html.replace("The Big Idea", "Other"), "https://hbr.org/big-ideas", recipe)


def test_jpm_rejects_partial_wrong_region_and_offset():
    recipe = DEC12_REPAIRS["f451dd0c3d136d6d947486868007"][1]
    docs = [{"title": f"Article {i}", "url": f"/apac/en/insights/article-{i}",
             "publishdate": "2026-12-01T00:00:00Z"} for i in range(100)]
    def read(rows, start=0):
        doc = {"response": {"docs": rows, "start": start, "numFoundExact": True}}
        return extract_articles(json.dumps(doc), recipe["fetch_url"], recipe)[0]
    assert len(read(docs)) == 100
    with pytest.raises(ValueError):
        read(docs, 12)
    with pytest.raises(ValueError):
        read(docs[:12])
    docs[0]["url"] = "/us/en/insights/other"
    with pytest.raises(ValueError):
        read(docs)
