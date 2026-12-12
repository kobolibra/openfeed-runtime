"""The official data API backing the China dashboard's original 24 indicators."""
import json
import math
from urllib.parse import urlencode, urlsplit

DASHBOARD = "https://data.worldbank.org/country/china?view=chart"
API_ROOT = "https://api.worldbank.org/v2/country/CHN/indicator/"
DEBT = "GC.DOD.TOTL.GD.ZS"
HUMAN_CAPITAL = "HD.HCI.OVRL"
WDI_CODES = (
    "AG.LND.FRST.ZS", "BX.KLT.DINV.WD.GD.ZS", "BX.TRF.PWKR.DT.GD.ZS",
    "EG.ELC.ACCS.ZS", "EG.ELC.RNWX.ZS", "EN.GHG.CO2.PC.CE.AR5",
    "ER.H2O.FWTL.ZS", "FP.CPI.TOTL.ZG", DEBT, "IQ.SPI.OVRL", "IT.NET.USER.ZS",
    "NY.GDP.MKTP.CD", "NY.GDP.MKTP.KD.ZG", "NY.GDP.PCAP.CD", "SG.GEN.PARL.ZS",
    "SH.STA.SMSS.ZS", "SI.POV.DDAY", "SL.UEM.TOTL.ZS", "SM.POP.NETM",
    "SP.DYN.LE00.IN", "SP.POP.GROW", "SP.POP.TOTL", "VC.IHR.PSRC.P5",
)
WDI_URL = API_ROOT + ";".join(WDI_CODES) + "?" + urlencode({
    "format": "json", "source": 2, "per_page": 250, "mrnev": 1,
})
HCI_URL = API_ROOT + HUMAN_CAPITAL + "?format=json&mrnev=1"
DEBT_PERIODS_URL = API_ROOT + ";".join(WDI_CODES) + "?" + urlencode({
    "format": "json", "source": 2, "per_page": 250, "mrv": 9,
})


async def read_observations(fetch_http, url, allowed_codes):
    effective, body, encoding = await fetch_http(url)
    parsed = urlsplit(effective)
    if parsed.scheme != "https" or parsed.hostname != "api.worldbank.org":
        raise ValueError("World Bank API redirected off its official origin")
    payload = json.loads(body.decode(encoding))
    if not isinstance(payload, list) or len(payload) != 2:
        raise ValueError("World Bank API did not return observations")
    metadata, rows = payload
    if (not isinstance(metadata, dict) or str(metadata.get("pages")) != "1"
            or not isinstance(rows, list) or str(metadata.get("total")) != str(len(rows))):
        raise ValueError("World Bank API response is incomplete")
    latest = {}
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("indicator"), dict):
            raise ValueError("Invalid World Bank observation")
        code = row["indicator"].get("id")
        label = row["indicator"].get("value")
        year = row.get("date")
        value = row.get("value")
        if (code not in allowed_codes or row.get("countryiso3code") != "CHN"
                or not isinstance(label, str) or not label.strip()
                or not isinstance(year, str) or not year.isascii() or not year.isdecimal() or len(year) != 4
                or "value" not in row
                or (value is not None and (type(value) not in (int, float) or not math.isfinite(value)))
                or (code, year) in seen):
            raise ValueError("Invalid World Bank China indicator identity or observation")
        seen.add((code, year))
        previous = latest.get(code)
        if previous is None or (value is not None and (previous[2] is None or year > previous[1])):
            latest[code] = (label, year, value)
    return latest


async def collect_china_dashboard(source_url, fetch_http):
    if source_url != DASHBOARD:
        raise ValueError("World Bank China API is restricted to the China dashboard")
    # The 9-period response includes explicit nulls for debt and covers
    # the current dashboard. Query older observations only for sparse series.
    latest = await read_observations(fetch_http, DEBT_PERIODS_URL, WDI_CODES)
    pages = 2
    if DEBT not in latest:
        raise ValueError("World Bank debt availability was not confirmed")
    sparse = {code for code in WDI_CODES if code != DEBT
              and (code not in latest or latest[code][2] is None)}
    if sparse:
        older = await read_observations(fetch_http, WDI_URL, WDI_CODES)
        latest.update({code: older[code] for code in sparse if code in older})
        pages += 1
    latest.update(await read_observations(fetch_http, HCI_URL, (HUMAN_CAPITAL,)))
    if latest.keys() != set(WDI_CODES) | {HUMAN_CAPITAL} or any(
        value is None and code != DEBT for code, (_, _, value) in latest.items()
    ):
        raise ValueError("World Bank API did not cover the original 24 China indicators")
    entries = []
    for code, (label, year, value) in latest.items():
        if value is None:
            display = "No data available"
        elif code == "SP.POP.TOTL":
            display = f"{value / 1e9:.2f} ({year} billion)"
        elif code == "NY.GDP.MKTP.CD":
            display = f"{value / 1e12:.1f} ({year} trillion)"
        else:
            display = f"{value:,.3f}".rstrip("0").rstrip(".") + f" ({year})"
        entries.append({
            "title": f"{label} — {display}",
            "url": f"https://data.worldbank.org/indicator/{code}?locations=CN",
            "summary": f"Most recent value: {display}",
            "published_at": None,
        })
    return entries, {"pages_fetched": pages, "items_found": len(entries), "limit_reached": False}
