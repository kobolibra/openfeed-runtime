"""Update verified production recipes on isolated cycle databases."""
import hashlib
import json

from openfeed.world_bank import WDI_URL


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


# Each repair is pinned to the previous source URL and recipe. Link moves were
# matched against the publisher listing and preserve the original item GUID.
PUBLISHER_REPAIRS = {
    "8ec4c9da20a6ac465cf510ca03ee": (
        "1b06de260ffd302d5cc85beabe9faba9ab39ea131b428136d2ec012be80cb2ee",
        None,
        {
            "fetch_url": WDI_URL,
            "world_bank_china_api": True,
        },
        (),
    ),
    "3a5915df96d8f9e31c307348f558": (
        "2c392eb2d2122306e1ccf36a3bfc4287760fedf3c3ca417c736f16cfce456f4c",
        'https://www.bny.com/corporate/global/en/insights.html',
        {},
        (),
    ),
    "f451dd0c3d136d6d947486868007": (
        "404d162efd93331f40727d623e938e7d15c793fa704ffd6d33ab44e5390d7b4a",
        None,
        {
            "item_selector": 'main #insights-grid-container article:has(a.insights-card-headline-wrap[href^="/apac/en/insights/"])',
            "fields": {
                "title": 'a[data-insights-card-link] img@alt ?? .insights-card-headline',
                "link": 'a.insights-card-headline-wrap@href',
                "date": 'p.text-eyebrow2.text-warm-gray-600',
                "summary": '',
            },
        },
        (),
    ),
    "f3aeed2b77be805012e0b45a2b4c": (
        "eb13fee01e93a33851c601478e3cfdf3bcfbd0755686b8c948cf4f149f68cb77",
        'https://economic-research.bnpparibas.com/en/country/china',
        {
            "mode": 'css',
            "required_selectors": ['main #country-title', 'link[rel="canonical"][href$="/en/country/china"]'],
            "item_selector": 'main article.publication-article-card, main article:has(h3.publication-search-article-title a)',
            "fields": {
                "title": '.publication-article-title a ?? .publication-search-article-title a',
                "link": '.publication-article-title a@href ?? .publication-search-article-title a@href',
                "date": 'time@datetime',
                "summary": '.publication-search-article-summary',
            },
        },
        (
            (
                "10387a3ff7e3b1484f18c47472513703d6022e9b837957ef85f6766eeeb72d3d",
                "https://economic-research.bnpparibas.com/en/articles/china-i-a-two-speed-economy-25-11-2026-45445",
            ),
            (
                "ef443e3323b9c17c75aac90b0696a19d03b73253845762371e9182051e28d30c",
                "https://economic-research.bnpparibas.com/en/articles/why-china-resists-rebalancing-its-growth-model-26-10-2026-45352",
            ),
            (
                "feee3eb4f13fe2db532e660ce45341c4bc55580700a27781b41e2bca7b83419b",
                "https://economic-research.bnpparibas.com/en/articles/when-it-comes-to-china-europe-should-focus-less-on-its-trade-deficits-and-more-on-its-investments-05-10-2026-45298",
            ),
            (
                "3c3746828eaf0a9869f30229663e8429d58d04aa1225d01b89c01e7bd45a193e",
                "https://economic-research.bnpparibas.com/en/articles/strategic-product-vulnerability-china-least-then-europe-and-then-the-us--16-09-2026-45252",
            ),
            (
                "9b83a1b2f4a530c2d2517c174329df3c1389ab205853dfa565c8bc3d1009c416",
                "https://economic-research.bnpparibas.com/en/articles/china-strengths-and-imbalances-20-07-2026-45112",
            ),
            (
                "ca4b8f1c14d55b93ab9f2e172e887e0bf0f6fc7a72d04160b5831d1796fd5758",
                "https://economic-research.bnpparibas.com/en/articles/up-against-china-s-industrial-surge-europe-has-strengths-but-is-seeking-a-strategy-18-05-2026-44963",
            ),
            (
                "2cbe81b50db35de46340022debdad45f2d028c5fc96ec78d5caded09f7d123c3",
                "https://economic-research.bnpparibas.com/en/articles/china-s-15th-five-year-plan-prioritising-power-over-addressing-imbalances-11-05-2026-44951",
            ),
            (
                "87f1000ad88152c8ae79f6345c18eb12ddc5019b3475bce56608491634505c2c",
                "https://economic-research.bnpparibas.com/en/articles/china-serenity-21-04-2026-44852",
            ),
            (
                "abf17f5edf279f609ad357e6284612c8f08237c8a5c9117ec88802eacd818a5d",
                "https://economic-research.bnpparibas.com/en/articles/china-innovation-and-ai-driving-economic-development-06-03-2026-44717",
            ),
            (
                "8e69a6aa1dae766cfdc69663b328fcec48a4c641eda0b04f3ea5ebb49a41d598",
                "https://economic-research.bnpparibas.com/en/articles/us-china-tariffs-and-the-global-reallocation-of-chinese-exports-implications-for-italy-04-03-2026-44762",
            ),
            (
                "312d755f12296cecc78c0bb95fe314c78b817fc29170c08e2de78b488ad7dccc",
                "https://economic-research.bnpparibas.com/en/articles/china-optimism-among-exporters-at-the-year-end-but-caution-among-households-23-01-2026-44618",
            ),
            (
                "d04c487d0b4d59bd70d51e3bf94edcd739c367eb333af4b5ec166f3404e1c852",
                "https://economic-research.bnpparibas.com/en/articles/emerging-economies-solid-growth-limited-room-for-manoeuvre-04-12-2025-44458",
            ),
            (
                "f42af39d8433cf2abf54ecbcde53c6365bf70f06ebcbafeb430f23c463097c16",
                "https://economic-research.bnpparibas.com/en/articles/china-a-confirmed-export-powerhouse-with-an-unbalanced-growth-model-14-11-2025-44376",
            ),
            (
                "afe813dba528358a5b7a6ba790c55111283f93d0a3f9e48ec6d7c9525171a5f8",
                "https://economic-research.bnpparibas.com/en/articles/china-gloomy-mood-during-the-summer-06-10-2025-43309",
            ),
        ),
    ),
    "c6d6e9d90e5212f64b9cd81785c8": (
        "0ae61c352984de626d6b9835cfc3e6576aa68ddd5a0dd95bef8bcaeb423b3c59",
        'https://himcap.com/cn/library',
        {
            "item_selector": 'article:has(h3):has(a[href$=".pdf"]):not(:has(a:not([href$=".pdf"])))',
            "fields": {
                "title": 'h3',
                "link": 'a[href$=".pdf"]@href',
                "date": 'h3 + p',
                "summary": '',
            },
        },
        (
            (
                "d1e5a9c3385a60b6db67b7c7cabf1609c389e33271fa9457e0ef645fb60447af",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/af1e091315c94259e026e337961c00bb_Tribute-to-Warren-Buffett-CN.pdf",
            ),
            (
                "7a79328561b8825f375b5a8d00b1aadda7230d0316be3093b7d28bb5abe046fc",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/9538abf4d_graham-dodd-luncheon-2026-chinese.pdf",
            ),
            (
                "98a0383c53a075dec281b22ff44af90cc62c102a8d69860a0f6dbdbf200cd074",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/06e021196_remembering-charlie-munger-2023-cn.pdf",
            ),
            (
                "652f5cc7ec7a94f4860d00f9b7d976bbae6b680230ca79ce712f4ad945588532",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/3f7c08035_book-review-2019-cn.pdf",
            ),
            (
                "424223a0172cf3bc4b748a04f59ccbc17dfeffb478e577204889ff25f85f2df4",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/c3a6d8a0c_on-modernization-2018-cn.pdf",
            ),
            (
                "12df060fb30ce4defec56b00c783712e3992826c02b53a1a3385f9741c9fc808",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/848b2a7b9_prospect-of-value-investing-in-china-2015-cn.pdf",
            ),
            (
                "52d1f335de33f392425d85a06381953f03cf199bfd60a42a12a88a15ec840b5a",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/b1056f86c_on-modernization-2014-cn.pdf",
            ),
            (
                "7ef2bcb59ca4e28d36c2b623367e32e0b391fa02571bfcf0ae58eae9a4d788b9",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/a8c5b7515_poor-charlies-almanack-chinese-foreword-2011.pdf",
            ),
            (
                "102e0221c122a9eb09c5307fc128fd09c21e86876d68d0504867f7e4f6fd016f",
                "https://base44.app/api/apps/6afebd70f92dbafe0120fb31/files/mp/public/6afebd70f92dbafe0120fb31/106de1a59_recommended-reading-list-cn.pdf",
            ),
        ),
    ),
    "1c7ede2f7e826f14252ad4414976": (
        "a61a2f9b8d8d7366b7b45609e33b9630faa7b6ab5aa46059910360d2880b7491",
        None,
        {
            "date_format": 'day_month_year_dots',
        },
        (),
    ),
    "f3a3f345cb25a68a0ed3494f64b8": (
        "44336d04433af1764831a15176c8e217c8f52ad53e15fdf2b1c87238bfdc2b1b",
        None,
        {
            "item_selector": 'main li.article-tile.cat-todaysmarkets',
        },
        (
            (
                "00fb8fad597bf61d441f75276bf310846a801ae9599d49fcf4f46e986b1fb8b1",
                "https://www.ml.com/content/ml/en/articles/renewable-energy-investments.html",
            ),
            (
                "051bb133a5550332858b7aeb1c92b54c7ac1a66ee47d3ed79d5f698a3fa89652",
                "https://www.ml.com/content/ml/en/articles/will-the-fed-cut-rates-bond-market-outlook.html",
            ),
            (
                "08d59114e29a037c016bf4d7cd8238cdc404477194c278c2df4d5f2df9ede3ce",
                "https://www.ml.com/content/ml/en/articles/energy-security-geopolitical-risk-markets.html",
            ),
            (
                "092058721e6ce1486a7164916c6fadf89c08f9950a360aef28599f82dadd9354",
                "https://www.ml.com/content/ml/en/articles/will-precious-metals-keep-their-shine.html",
            ),
            (
                "1ba520f949c7d9a3c8100ff429289e00dd148c47ce5ece903a3ade4c3e6017fd",
                "https://www.ml.com/content/ml/en/articles/q2-2026-market-update.html",
            ),
            (
                "2ed26404cf3c0da42c15a67391c047ca1475e1c42ff4de973f054841e811f7dd",
                "https://www.ml.com/content/ml/en/articles/market-update-michael-hartnett.html",
            ),
            (
                "30915e39341cbf3e3b77ddba5b0636f833959859c18c349d7d0a4af873cb8c08",
                "https://www.ml.com/content/ml/en/articles/bond-yields-jump-new-fed-chair.html",
            ),
            (
                "32dfeffae013d081151688c07e85833273726b6027c60b57ae8cd34bfafaad20",
                "https://www.ml.com/content/ml/en/articles/emerging-markets-outlook-2026.html",
            ),
            (
                "4b0eb0772a4c918ebcb58ade0846652d63ce6cbee9403e7b952d53f51e2df405",
                "https://www.ml.com/content/ml/en/articles/dealing-with-the-markets-latest-roller-coaster-ride.html",
            ),
            (
                "50487331cc4777eeadfde5e48d06c4467967a16176b89445d373f0c227c06ec7",
                "https://www.ml.com/content/ml/en/articles/ai-investment-opportunities.html",
            ),
            (
                "7abc106ed04c1f6414f9f21f895cc9a2bae3df3a1180778db7f1531f36e3cf73",
                "https://www.ml.com/content/ml/en/articles/washington-update.html",
            ),
            (
                "7e2e9d72a75eaf765e38878e1749e3888bc31e29a0d3566b3d28e393fc736e55",
                "https://www.ml.com/content/ml/en/articles/2026-investment-trends-outlook.html",
            ),
            (
                "81bc2b5d198eb3bc97f41879700496010bd6c6ee22f979e1fcc0e85ee606832c",
                "https://www.ml.com/content/ml/en/articles/physical-ai-investment-outlook.html",
            ),
            (
                "9e1e9e2d9f1717cc6596c1caaabefb860371adb58707d8de91b21dba1259cb97",
                "https://www.ml.com/content/ml/en/articles/us-equity-resilience-market-outlook.html",
            ),
            (
                "b5e6c82c99b27b2ff159e1a29f809fc0dcd60df9035ca25848b2c057040de9be",
                "https://www.ml.com/content/ml/en/articles/small-cap-stocks-outlook.html",
            ),
            (
                "be6674078218b32bab9ea097e42b01830e943ebd9b3f2b77b3824717117d8c81",
                "https://www.ml.com/content/ml/en/articles/bond-market-outlook-rising-rates.html",
            ),
            (
                "c399c317c7f28df3dae085c8d3385d28b8d427c72dcee2b63b2842ca90d3c48e",
                "https://www.ml.com/content/ml/en/articles/us-economy-recession-outlook-2025.html",
            ),
            (
                "c8899a96f42c191fae9e293e2be88701f48d4171ea0dadd65d38ffb5c652bf17",
                "https://www.ml.com/content/ml/en/articles/declining-dollar.html",
            ),
            (
                "d0534fc4723badf8b6d3a6f15f2dcb4356d05e9099fd87461593849873e7dc04",
                "https://www.ml.com/content/ml/en/articles/fixed-income-market-volatility.html",
            ),
            (
                "d1c30b29cda4edb80a17e3293b928feb8d54263fea52d11bd1491de0cc0db0bd",
                "https://www.ml.com/content/ml/en/articles/september-stock-market-seasonality.html",
            ),
            (
                "d2ccc0ab9b7f29822f35074bb21ec565e3e045061562a0ab4f1bab042b29eea8",
                "https://www.ml.com/content/ml/en/articles/daily-market-insights-recent.html",
            ),
            (
                "d755f80e0099457f45cc22d6b89ff50ee31d811bc22d47faadc840db40f30a22",
                "https://www.ml.com/content/ml/en/articles/weathering-the-ups-and-downs-of-the-markets.html",
            ),
            (
                "dcce975aa5f6caed730eba2d8cef1d4ea51a73b33a8005f5bafa3118907a4382",
                "https://www.ml.com/content/ml/en/articles/wealth-strategies-webinar.html",
            ),
            (
                "dce836e8b8ae61fb3a2692d521741685b70fc068241ef935adf8163fa15715a6",
                "https://www.ml.com/content/ml/en/articles/business-owner-webinar.html",
            ),
            (
                "e7dcccebfdf7ed99b1f02eba30b0fe1ed27826c6fb86595aaed43f609401eae2",
                "https://www.ml.com/content/ml/en/articles/2026-midterms-stock-market-outlook.html",
            ),
            (
                "f2d794415e635c942f3d4e88ca0c784b35c2521161af394972445f072a9f0de2",
                "https://www.ml.com/content/ml/en/articles/investing-in-sp-500-companies.html",
            ),
            (
                "f414b0b86a52f09c74b956e5521a6129abc3a3c5fcfcd2b569d277637cca4883",
                "https://www.ml.com/content/ml/en/articles/tax-aware-portfolio-construction.html",
            ),
            (
                "f7c10a4a4788ff3ad1d713ac744dff89bec1809b84e3bd4b8e3101f097162c76",
                "https://www.ml.com/content/ml/en/articles/fixed-income-market-outlook-2025.html",
            ),
            (
                "f7eddc236e8a1d1b0fa6a8a63124e03db9506277ed3be75b698f8bc7d0bd0f9c",
                "https://www.ml.com/content/ml/en/articles/2026-outlook-preview.html",
            ),
            (
                "fc9b2286cdca3caa7d72e3edea45e24a55b1863dfa5dc262eef3c0cb3221d1e4",
                "https://www.ml.com/content/ml/en/articles/healthcare-sector-outlook.html",
            ),
            (
                "135e241dc9784cd8ba30d99903c35b360bbc0c415a7afcbf7e0afd9078c1d6b2",
                "https://www.ml.com/content/ml/en/articles/market-trends.html",
            ),
            (
                "8c3d7fefd2b8d2b04ff4735a05bacbf0336b473f69311b3297b7d5e2b5b02516",
                "https://www.ml.com/content/ml/en/articles/the-investment-exchange-private-markets.html",
            ),
            (
                "4cc414e26f185f5a87184d645e281200990765ed868582438928cc3fba168bc7",
                "https://www.ml.com/content/ml/en/articles/2027-market-outlook.html",
            ),
            (
                "691d4bbab492a1ee8cc8bb2352cda47a5f52e9713815b9d347339cbf7a871446",
                "https://www.ml.com/content/ml/en/articles/outlook-ml.html",
            ),
        ),
    ),
}

DEC12_REPAIRS = {
    "694dbeab087f3ed0ca6f243a435b": (
        "c6e3e113e02a2b518eae9882b08dbb5206bbedb86470db39e1976007b2e3e04a",
        {"dbs_economics": True, "min_items": 8, "min_dated_pct": 100},
    ),
    "e421960cd65285a070c5056b6d52": (
        "e1359e56b59e5730689a561b63cf1cbf3bd2ca23977d1cbc354aee9c923a08be",
        {"date_format": "italian_month", "min_dated_pct": 75},
    ),
    "dc84124b59341b4a2ee85458bae1": (
        "a51b7fe89a451281f3a0cee550cd8b64690d656aecee4d704000d95a375bc958",
        {
            "date_format": "editorial_timestamp", "min_dated_pct": 75,
            "fields": {"title": "h2,h3", "link": "h2 a,h3 a@href",
                       "date": '.jet-listing-dynamic-field__content:-soup-contains-own(" | ")',
                       "summary": ".jet-listing-dynamic-field__content p"},
        },
    ),
    "b107d4252ea0aa97e2da71ff1ed0": (
        "2a628330273b1171d66e1f3ca3eb17855fe29a8bf212ee45aa3007dbbf390757",
        {
            "required_selectors": ['h1:-soup-contains("The Big Idea")',
                                   'h2:-soup-contains("Previous Big Idea series")'],
            "item_selector": (
                'h2:has(a:is([href^="/20"],[href^="https://hbr.org/20"])), '
                'li:has(h3 a:is([href^="/20"],[href^="https://hbr.org/20"]))'
                ':not(:has(li)), li.tile-small:has(.series-article-title a)'
            ),
            "fields": {
                "title": ".series-article-title a ?? h3 a ?? a",
                "link": ".series-article-title a@href ?? h3 a@href ?? a@href",
                "date": "time", "summary": ".series-summary",
            },
            "min_items": 30,
        },
    ),
    "f451dd0c3d136d6d947486868007": (
        "a9d9af3c0badc653c3c995f0e85081df2b4d335aa3f318cf16aa0c7544cbb1c8",
        {
            "mode": "json", "request_method": "POST",
            "fetch_url": "https://privatebank.jpmorgan.com/apac/en/insights/_jcr_content.insightsSwitch.html?sort=recent",
            "request_json": {"rows": 100, "start": 0},
            "json_contract": {"response.start": 0, "response.numFoundExact": True},
            "item_selector": "response.docs",
            "fields": {"title": "title", "link": "url", "date": "publishdate", "summary": "description"},
            "min_items": 100, "min_dated_pct": 100,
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
    for feed_id, (expected_digest, source_url, changes, item_url_updates) in PUBLISHER_REPAIRS.items():
        feed = store.get(feed_id)
        if not feed or not feed["enabled"]:
            continue
        original = json.dumps([feed["source_url"], feed["recipe"]], sort_keys=True)
        if hashlib.sha256(original.encode()).hexdigest() != expected_digest:
            continue
        store.update(
            feed_id,
            {"source_url": source_url or feed["source_url"], "recipe": {**feed["recipe"], **changes}},
            action="repair_publisher_20261211",
            preserve_schedule=True,
            item_url_updates=item_url_updates,
        )
        updated.append(feed_id)
    for feed_id, (digest, changes) in DEC12_REPAIRS.items():
        feed = store.get(feed_id)
        if not feed or not feed["enabled"]:
            continue
        original = json.dumps([feed["source_url"], feed["recipe"]], sort_keys=True)
        if hashlib.sha256(original.encode()).hexdigest() != digest:
            continue
        store.update(feed_id, {"recipe": {**feed["recipe"], **changes}},
                     action="repair_publisher_20261212", preserve_schedule=True)
        if feed_id not in updated:
            updated.append(feed_id)
    return updated
