import json

import pytest

from openfeed.pagination import collect_pages
from openfeed.world_bank import DASHBOARD, DEBT, DEBT_PERIODS_URL, HCI_URL, HUMAN_CAPITAL, WDI_CODES, WDI_URL


def observation(code, value, year="2024", country="CHN"):
    return {
        "indicator": {"id": code, "value": code},
        "countryiso3code": country,
        "date": year,
        "value": value,
    }


def collector(wdi, periods=None):
    responses = {
        WDI_URL: wdi,
        DEBT_PERIODS_URL: wdi if periods is None else periods,
        HCI_URL: [observation(HUMAN_CAPITAL, 0.653, "2020")],
    }
    requested = []

    async def fetch(url):
        requested.append(url)
        rows = responses[url]
        payload = [{"pages": 1, "total": len(rows)}, rows]
        return url, json.dumps(payload).encode(), "utf-8"

    return fetch, requested


@pytest.mark.asyncio
async def test_dashboard_keeps_24_existing_links_with_zero_and_verified_null():
    fetch, requested = collector([observation(code, 0) for code in WDI_CODES if code != DEBT] + [observation(DEBT, None)])
    rows, metrics = await collect_pages(DASHBOARD, {"world_bank_china_api": True}, fetch, None)
    assert requested == [DEBT_PERIODS_URL, HCI_URL]
    assert metrics["items_found"] == 24
    assert {row["url"] for row in rows} == {
        f"https://data.worldbank.org/indicator/{code}?locations=CN"
        for code in (*WDI_CODES, HUMAN_CAPITAL)
    }
    by_id = {row["title"].split(" — ")[0]: row for row in rows}
    assert by_id["SI.POV.DDAY"]["title"].endswith("0 (2024)")
    assert by_id[DEBT]["title"].endswith("No data available")
    assert all(row["published_at"] is None for row in rows)


@pytest.mark.asyncio
async def test_dashboard_rejects_incomplete_or_wrong_country_data():
    fetch, _ = collector([observation(DEBT, None)])
    with pytest.raises(ValueError, match="original 24"):
        await collect_pages(DASHBOARD, {"world_bank_china_api": True}, fetch, None)
    fetch, _ = collector([observation(DEBT, None, country="USA")])
    with pytest.raises(ValueError, match="identity"):
        await collect_pages(DASHBOARD, {"world_bank_china_api": True}, fetch, None)


@pytest.mark.asyncio
async def test_dashboard_api_cannot_change_another_feed_scope():
    fetch, requested = collector([])
    with pytest.raises(ValueError, match="restricted"):
        await collect_pages("https://example.org", {"world_bank_china_api": True}, fetch, None)
    assert requested == []


@pytest.mark.asyncio
async def test_sparse_series_only_uses_extra_request_when_needed():
    periods = [observation(code, None if code in (DEBT, "SI.POV.DDAY") else 1)
               for code in WDI_CODES]
    fetch, calls = collector([observation("SI.POV.DDAY", 2, "2015")], periods)
    rows, metrics = await collect_pages(DASHBOARD, {"world_bank_china_api": True}, fetch, None)
    assert calls == [DEBT_PERIODS_URL, WDI_URL, HCI_URL]
    assert metrics["pages_fetched"] == 3
    assert any("2 (2015)" in row["title"] for row in rows)


@pytest.mark.asyncio
async def test_no_debt_row_does_not_mean_verified_null():
    fetch, _ = collector([observation(code, 1) for code in WDI_CODES if code != DEBT])
    with pytest.raises(ValueError, match="debt availability"):
        await collect_pages(DASHBOARD, {"world_bank_china_api": True}, fetch, None)


def test_scoped_api_deadline_respects_explicit_overrides(monkeypatch):
    from openfeed.security import _request_timeout
    monkeypatch.delenv("OPENFEED_FETCH_TIMEOUT", raising=False)
    assert _request_timeout(HCI_URL) == _request_timeout(DEBT_PERIODS_URL) == 30
    assert _request_timeout(HCI_URL + "&other=1") == 15
    monkeypatch.setenv("OPENFEED_FETCH_TIMEOUT", "9")
    assert _request_timeout(WDI_URL) == 9
