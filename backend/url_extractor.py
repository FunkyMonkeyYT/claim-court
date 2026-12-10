import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

URL_PATTERN = re.compile(r"https?://[^\s<>\"'\]\)]+", re.IGNORECASE)

DESKTOP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


class UrlExtractionError(Exception):
    """Raised when a submitted URL cannot be safely or legally extracted (mapped to HTTP 422)."""


@dataclass
class ResolvedClaimInput:
    claim_text: str
    source_url: Optional[str] = None
    source_title: Optional[str] = None
    source_author: Optional[str] = None


def _is_x_or_twitter(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in ("x.com", "www.x.com", "twitter.com", "www.twitter.com", "mobile.twitter.com")


async def _extract_x_post(client: httpx.AsyncClient, url: str, extra_notes: str) -> ResolvedClaimInput:
    oembed_url = "https://publish.twitter.com/oembed"
    try:
        resp = await client.get(oembed_url, params={"url": url, "omit_script": "true"})
    except httpx.HTTPError as exc:
        raise UrlExtractionError(
            f"Could not reach X/Twitter oEmbed service ({exc.__class__.__name__}). "
            "Please paste the post text directly."
        ) from exc

    if resp.status_code in (401, 403, 429):
        raise UrlExtractionError(
            f"X/Twitter returned HTTP {resp.status_code} when resolving this post. "
            "Please paste the post text directly."
        )
    if resp.status_code >= 400:
        raise UrlExtractionError(
            f"X/Twitter post could not be retrieved (HTTP {resp.status_code}). "
            "It may be private, deleted, or restricted—please paste the post text directly."
        )

    data = resp.json()
    author_name = (data.get("author_name") or "Unknown Author").strip()
    html_fragment = data.get("html") or ""
    soup = BeautifulSoup(html_fragment, "html.parser")
    blockquote = soup.find("blockquote")
    # Extract clean tweet text from the first <p> inside blockquote if present, else full blockquote text
    p_tag = blockquote.find("p") if blockquote else soup.find("p")
    tweet_text = (p_tag.get_text(" ", strip=True) if p_tag else soup.get_text(" ", strip=True)).strip()

    if not tweet_text:
        raise UrlExtractionError(
            "No readable post text could be extracted from that X/Twitter URL. "
            "Please paste the post text directly."
        )

    parts = [f'X Post by {author_name}: "{tweet_text}"']
    if extra_notes:
        parts.append(f"Submitter Note: {extra_notes}")

    return ResolvedClaimInput(
        claim_text="\n".join(parts),
        source_url=url,
        source_title=f"X Post by {author_name}",
        source_author=author_name,
    )


async def _extract_article(client: httpx.AsyncClient, url: str, extra_notes: str) -> ResolvedClaimInput:
    try:
        resp = await client.get(url, headers=DESKTOP_HEADERS)
    except httpx.HTTPError as exc:
        raise UrlExtractionError(
            f"Could not fetch article URL ({exc.__class__.__name__}). "
            "Please paste the headline or key paragraph directly."
        ) from exc

    if resp.status_code in (401, 403, 429):
        host = urlparse(url).hostname or "this site"
        raise UrlExtractionError(
            f"Access blocked by {host} (HTTP {resp.status_code} — paywall or bot protection). "
            "Please paste the article headline or key paragraph directly."
        )
    if resp.status_code >= 400:
        raise UrlExtractionError(
            f"Could not retrieve article (HTTP {resp.status_code}). "
            "Please paste the headline or key paragraph directly."
        )

    soup = BeautifulSoup(resp.text, "html.parser")
    title = (soup.title.get_text(" ", strip=True) if soup.title else "").strip()

    og_desc_tag = soup.find("meta", attrs={"property": "og:description"})
    og_desc = (og_desc_tag.get("content") or "").strip() if og_desc_tag else ""

    paragraphs: list[str] = []
    total_chars = 0
    for p in soup.find_all("p"):
        text = p.get_text(" ", strip=True)
        if len(text) <= 40:
            continue
        if total_chars + len(text) > 3000:
            remaining = 3000 - total_chars
            if remaining > 60:
                paragraphs.append(text[:remaining].rstrip() + "...")
            break
        paragraphs.append(text)
        total_chars += len(text)

    if not paragraphs and not og_desc:
        raise UrlExtractionError(
            "No readable article text could be extracted from that URL (it may be paywalled or JavaScript-rendered). "
            "Please paste the headline or key paragraph directly."
        )

    sections: list[str] = []
    if title:
        sections.append(f"Source Headline: {title}")
    if og_desc:
        sections.append(f"Summary: {og_desc}")
    if paragraphs:
        sections.append("Article Excerpt:\n" + "\n\n".join(paragraphs))
    if extra_notes:
        sections.append(f"Submitter Note: {extra_notes}")

    return ResolvedClaimInput(
        claim_text="\n\n".join(sections),
        source_url=url,
        source_title=title or (urlparse(url).hostname or url),
        source_author=None,
    )


async def resolve_claim_input(raw_input: str) -> ResolvedClaimInput:
    cleaned = raw_input.strip()
    match = URL_PATTERN.search(cleaned)
    if not match:
        return ResolvedClaimInput(claim_text=cleaned)

    url = match.group(0).rstrip(".,;:")
    extra_notes = (cleaned[: match.start()] + " " + cleaned[match.end() :]).strip()

    async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
        if _is_x_or_twitter(url):
            return await _extract_x_post(client, url, extra_notes)
        return await _extract_article(client, url, extra_notes)
