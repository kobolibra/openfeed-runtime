"""Read only the Economics component embedded in DBS's public Singapore listing."""
import json
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

LISTING = "https://www.dbs.com.sg/private-banking/aics/economics/index.page"


def economics(html, url, parse_date, clean_text):
    if url != LISTING:
        raise ValueError("DBS Economics listing changed origin or path")
    node = BeautifulSoup(html, "lxml").select_one('script#__NEXT_DATA__[type="application/json"]')
    if not node or not node.string:
        raise ValueError("Missing DBS listing data")
    components = json.loads(node.string)["props"]["pageProps"]["pageComponents"]
    sections = [c["__response__"] for c in components if isinstance(c, dict)
                and isinstance(c.get("__response__"), dict)
                and c["__response__"].get("sectionTitle") == "Global Economics"]
    if len(sections) != 1 or sections[0]["initialFilters"].get("Category") != "Economics":
        raise ValueError("DBS Economics category missing or ambiguous")
    items = {}
    for key in ("pinnedArticles", "taggedArticles"):
        records = sections[0][key]
        if not isinstance(records, list) or len(records) > 100 or (key == "taggedArticles" and not records):
            raise ValueError("Unexpected DBS list size")
        for record in records:
            source = record["_source"]
            if not any(f.get("facet-type") == "IACategory" and f.get("facet-value") == "Economics"
                       for f in source["string_facet"]):
                raise ValueError("DBS item outside Economics")
            data = source["results_data"]
            path = data["RelativeDCRPath"]
            if not re.fullmatch(r"templatedata/article/generic/data/en/GR/\d{6}/[\w.-]+\.xml", path):
                raise ValueError("Unexpected DBS article path")
            stamp = source["date_sort"]["PublishedDate"]
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", stamp):
                raise ValueError("Missing DBS publication date")
            # DBS provides no timezone. Keep the calendar date shown on the card.
            date = parse_date(stamp[:10])
            title = data["Title"]
            if not date or not isinstance(title, str) or not title.strip():
                raise ValueError("Invalid DBS article metadata")
            link = urljoin(url, path)
            items[link] = dict(url=link, title=clean_text(title, 300), published_at=date,
                               summary=clean_text(data.get("Summary"), 2000))
    if len(items) > 100:
        raise ValueError("DBS response exceeds the article limit")
    return list(items.values()), "Global Economics"
