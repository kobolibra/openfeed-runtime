import json

import pytest

from openfeed.dbs import LISTING
from openfeed.extract import extract_articles, parse_json_date


def record(slug):
    return {"_source": {
        "string_facet": [{"facet-type": "IACategory", "facet-value": "Economics"}],
        "date_sort": {"PublishedDate": "2026-12-11 11:41:00"},
        "results_data": {"Title": "Economic research", "RelativeDCRPath":
                         f"templatedata/article/generic/data/en/GR/122026/{slug}.xml"},
    }}


def read(rows, url=LISTING, category="Economics"):
    section = {"sectionTitle": "Global Economics", "initialFilters": {"Category": category},
               "pinnedArticles": [record("first")], "taggedArticles": rows}
    doc = {"props": {"pageProps": {"pageComponents": [{}, {"__response__": section}]}}}
    html = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(doc)}</script>'
    return extract_articles(html, url, {"dbs_economics": True})[0]


def test_dbs_joins_featured_and_tagged_cards_preserving_the_card_urls():
    rows = read([record("first"), record("second")])
    assert len(rows) == 2
    assert rows[1]["url"] == LISTING.removesuffix("index.page") + "templatedata/article/generic/data/en/GR/122026/second.xml"
    assert rows[0]["published_at"] == "2026-12-11T00:00:00+00:00"


def test_dbs_enforces_scope_and_listing_contract():
    with pytest.raises(ValueError):
        read([])
    with pytest.raises(ValueError):
        read([record("second")], category="Equities")
    with pytest.raises(ValueError):
        read([record("../other")])
    with pytest.raises(ValueError):
        read([record("second")], url="https://example.org")
    other = record("other")
    other["_source"]["string_facet"] = []
    with pytest.raises(ValueError):
        read([other])


def test_publisher_dates_require_a_complete_calendar_day():
    it = {"date_format": "italian_month"}
    uk = {"date_format": "editorial_timestamp"}
    assert parse_json_date("02 dic 2026", it).startswith("2026-12-02")
    assert parse_json_date("08 ott 2026", it).startswith("2026-10-08")
    assert parse_json_date("31 feb 2026", it) is None
    assert parse_json_date("dic 2026", it) is None
    assert parse_json_date("11 December, 2026 | 11:56am", uk).startswith("2026-12-11")
    assert parse_json_date("December, 2026 | 11:56am", uk) is None
