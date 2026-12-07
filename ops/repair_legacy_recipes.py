"""Update the four production recipes affected by the December markup changes."""
import hashlib
import json


CAPITAL_FIELDS = {
    "title": "h3",
    "link": ":scope@href",
    "date": "time@datetime",
    "summary": ".listing-compact-item__excerpt",
}

REPAIRS = {
    "63f21928026673f1b555b625b882": (
        "01bb87d181ebdc8d5d764a49b07be21295bab93effbf8e988b7a2e100a4a7d91",
        {
            "item_selector": "main .search-view a.listing-compact-item:has(h3)",
            "required_selectors": [
                'main .search-view a[aria-current="page"][href*="product%3A1800"]',
            ],
            "fields": CAPITAL_FIELDS,
        },
    ),
    "9ac0bd99916b794c2381b0dc4583": (
        "dd7f38b1a44588c338b6169f3370f7482d4cea1e09bf3b28185ad2d264b2f053",
        {
            "item_selector": "main .inline-block-mk-content-listing a.listing-compact-item:has(h3)",
            "fields": CAPITAL_FIELDS,
        },
    ),
    "5667928b6c41735f365c5d6d946b": (
        "8dadb2ed8609e6105518dc247974dd583309f890d9b0a97f62794eb865e8021b",
        {
            "item_selector": ".facetwp-template .fl-loop-item:has(a.fl-button[href*='/fullerton-insights/'])",
            "fields": {
                "title": "h3.fl-heading",
                "link": "a.fl-button[href*='/fullerton-insights/']@href",
                "date": ".fl-rich-text:has(.badge-category) + .fl-rich-text p",
                "summary": "",
            },
        },
    ),
    "9ba09558fb3b7fdf34768dfeecbb": (
        "282bf13a758955654871f1dd34c539d24709e7509da9f73c3f1159b5d22f48e4",
        {
            "item_selector": ".dfp-post:has(a.discover-feed-item-link)",
            "fields": {
                "title": "h3 a.discover-feed-item-link",
                "link": "h3 a.discover-feed-item-link@href",
                "date": ".dfp-post__summary",
                "summary": ".dfp-post__summary",
            },
        },
    ),
}


def apply_repairs(store):
    """Apply to an isolated cycle database before selection and extraction."""
    updated = []
    for feed_id, (expected_digest, changes) in REPAIRS.items():
        feed = store.get(feed_id)
        if not feed or not feed["enabled"]:
            continue
        original = json.dumps([feed["source_url"], feed["recipe"]], sort_keys=True)
        if hashlib.sha256(original.encode()).hexdigest() != expected_digest:
            continue
        store.update(
            feed_id,
            {"recipe": {**feed["recipe"], **changes}},
            action="repair_markup_20261207",
            preserve_schedule=True,
        )
        updated.append(feed_id)
    return updated
