import asyncio
import hashlib
import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Literal, Optional
import httpx
from pydantic import BaseModel

HeadlineScope = Literal["NATIONAL", "INTERNATIONAL"]


class DailyHeadline(BaseModel):
    id: str
    scope: HeadlineScope
    section: str
    outlet: str
    title: str
    url: str
    published: str


class DailyHeadlinesResponse(BaseModel):
    date: str
    refreshed_at: str
    cached: bool
    headlines: List[DailyHeadline]


RSS_FEEDS: List[Dict[str, str]] = [
    {
        "scope": "NATIONAL",
        "section": "NATIONAL • INDIA",
        "outlet": "The Hindu",
        "url": "https://www.thehindu.com/news/national/feeder/default.rss",
    },
    {
        "scope": "NATIONAL",
        "section": "NATIONAL • POLICY",
        "outlet": "The Indian Express",
        "url": "https://indianexpress.com/section/india/feed/",
    },
    {
        "scope": "INTERNATIONAL",
        "section": "INTERNATIONAL • WORLD",
        "outlet": "BBC News",
        "url": "https://feeds.bbci.co.uk/news/world/rss.xml",
    },
    {
        "scope": "INTERNATIONAL",
        "section": "INTERNATIONAL • ECONOMY",
        "outlet": "BBC Business",
        "url": "https://feeds.bbci.co.uk/news/business/rss.xml",
    },
    {
        "scope": "INTERNATIONAL",
        "section": "INTERNATIONAL • GLOBAL",
        "outlet": "DW News",
        "url": "https://rss.dw.com/xml/rss-en-world",
    },
]

_DAILY_CACHE: Dict[str, DailyHeadlinesResponse] = {}


def _clean_text(raw: Optional[str]) -> str:
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    no_tags = re.sub(r"<[^>]+>", " ", unescaped)
    return " ".join(no_tags.split()).strip()


def _parse_rss_items(xml_text: str, feed: Dict[str, str], limit: int = 2) -> List[DailyHeadline]:
    items: List[DailyHeadline] = []
    root = ET.fromstring(xml_text)

    # Support standard RSS 2.0 (<channel>/<item>) and RDF/Atom (<item> or <entry>)
    nodes = root.findall(".//item")
    if not nodes:
        nodes = root.findall(".//{http://purl.org/rss/1.0/}item")
    if not nodes:
        nodes = root.findall(".//{http://www.w3.org/2005/Atom}entry")

    for node in nodes:
        title_el = node.find("title") or node.find("{http://purl.org/rss/1.0/}title") or node.find("{http://www.w3.org/2005/Atom}title")
        link_el = node.find("link") or node.find("{http://purl.org/rss/1.0/}link") or node.find("{http://www.w3.org/2005/Atom}link")
        pub_el = (
            node.find("pubDate")
            or node.find("{http://purl.org/dc/elements/1.1/}date")
            or node.find("{http://www.w3.org/2005/Atom}updated")
        )

        title = _clean_text(title_el.text if title_el is not None else "")
        url = ""
        if link_el is not None:
            url = (link_el.text or link_el.get("href") or "").strip()

        if not title or not url.startswith("http"):
            continue

        pub_raw = _clean_text(pub_el.text if pub_el is not None else "")
        item_id = hashlib.sha256(url.encode("utf-8")).hexdigest()[:10]
        items.append(
            DailyHeadline(
                id=item_id,
                scope=feed["scope"],  # type: ignore[arg-type]
                section=feed["section"],
                outlet=feed["outlet"],
                title=title,
                url=url,
                published=pub_raw[:25] if pub_raw else datetime.now().strftime("%Y-%m-%d"),
            )
        )
        if len(items) >= limit:
            break

    return items


async def _fetch_single_feed(client: httpx.AsyncClient, feed: Dict[str, str]) -> List[DailyHeadline]:
    resp = await client.get(
        feed["url"],
        headers={"User-Agent": "ClaimCourt-Newsroom/1.0 (+https://github.com/FunkyMonkeyYT/claim-court)"},
    )
    resp.raise_for_status()
    return _parse_rss_items(resp.text, feed, limit=2)


def _fallback_headlines(today: str) -> List[DailyHeadline]:
    return [
        DailyHeadline(
            id="fb-nat-1",
            scope="NATIONAL",
            section="NATIONAL • INDIA",
            outlet="The Hindu",
            title="RBI monitors liquidity conditions as retail inflation moderates across food baskets.",
            url="https://www.thehindu.com/business/Economy/",
            published=today,
        ),
        DailyHeadline(
            id="fb-nat-2",
            scope="NATIONAL",
            section="NATIONAL • POLICY",
            outlet="The Indian Express",
            title="Parliamentary panel reviews digital public infrastructure and telecom spectrum allocation.",
            url="https://indianexpress.com/section/india/",
            published=today,
        ),
        DailyHeadline(
            id="fb-int-1",
            scope="INTERNATIONAL",
            section="INTERNATIONAL • WORLD",
            outlet="BBC News",
            title="Global central banks weigh rate-cut timelines amid shifting energy and trade flows.",
            url="https://www.bbc.com/news/world",
            published=today,
        ),
        DailyHeadline(
            id="fb-int-2",
            scope="INTERNATIONAL",
            section="INTERNATIONAL • GLOBAL",
            outlet="DW News",
            title="European grid operators accelerate cross-border interconnectors to stabilize power tariffs.",
            url="https://www.dw.com/en/business/s-1431",
            published=today,
        ),
    ]


async def get_daily_headlines(force_refresh: bool = False) -> DailyHeadlinesResponse:
    today = datetime.now().strftime("%Y-%m-%d")

    if not force_refresh and today in _DAILY_CACHE:
        cached_resp = _DAILY_CACHE[today]
        return cached_resp.model_copy(update={"cached": True})

    collected: List[DailyHeadline] = []
    async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
        results = await asyncio.gather(
            *[_fetch_single_feed(client, feed) for feed in RSS_FEEDS],
            return_exceptions=True,
        )
        for res in results:
            if isinstance(res, list):
                collected.extend(res)

    if not collected:
        collected = _fallback_headlines(today)

    # Interleave National and International so both appear prominently at the top
    national = [h for h in collected if h.scope == "NATIONAL"]
    international = [h for h in collected if h.scope == "INTERNATIONAL"]
    interleaved: List[DailyHeadline] = []
    for idx in range(max(len(national), len(international))):
        if idx < len(national):
            interleaved.append(national[idx])
        if idx < len(international):
            interleaved.append(international[idx])

    response = DailyHeadlinesResponse(
        date=today,
        refreshed_at=datetime.now().strftime("%I:%M %p"),
        cached=False,
        headlines=interleaved[:8],
    )
    _DAILY_CACHE.clear()
    _DAILY_CACHE[today] = response
    return response
