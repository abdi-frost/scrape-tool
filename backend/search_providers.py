import os
import logging
from typing import List, Set
from urllib.parse import urlparse, quote_plus, parse_qs, unquote

import httpx
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

logger = logging.getLogger(__name__)

def get_provider() -> str:
    return os.getenv("SEARCH_PROVIDER", "mojeek").lower()

async def search(query: str, client: httpx.AsyncClient) -> List[str]:
    provider = get_provider()
    if provider == "mojeek":
        return await _search_mojeek(query, client)
    if provider in ("duckduckgo", "ddg"):
        return await _search_duckduckgo_html(query, client)
    if provider == "bing":
        return await _search_bing_api(query, client)
    if provider == "serpapi":
        return await _search_serpapi(query, client)
    # Fallback: try Mojeek if unknown provider
    logger.warning("Unknown provider '%s', defaulting to Mojeek", provider)
    return await _search_mojeek(query, client)

async def _search_mojeek(query: str, client: httpx.AsyncClient) -> List[str]:
    url = f"https://www.mojeek.com/search?q={quote_plus(query)}"
    logger.info("Provider=mojeek fetching: %s", url)
    r = await client.get(url, headers=HEADERS)
    soup = BeautifulSoup(r.text, "html.parser")

    links: Set[str] = set()
    # Try common result structures first
    for a in soup.select("h2 a, .result a"):
        href = a.get("href")
        if _is_valid_external(href):
            links.add(href)

    # Fallback: collect all anchors and filter
    if not links:
        for a in soup.find_all("a"):
            href = a.get("href")
            if _is_valid_external(href):
                links.add(href)

    logger.info("Provider=mojeek parsed %d links", len(links))
    return list(links)

def _is_valid_external(href: str | None) -> bool:
    if not href:
        return False
    if href.startswith("#"):
        return False
    try:
        p = urlparse(href)
    except Exception:
        return False
    if p.scheme not in ("http", "https"):
        return False
    # Exclude provider domain
    if p.netloc.endswith("mojeek.com"):
        return False
    return True

async def _search_duckduckgo_html(query: str, client: httpx.AsyncClient) -> List[str]:
    url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
    logger.info("Provider=duckduckgo fetching: %s", url)
    r = await client.get(url, headers=HEADERS)
    soup = BeautifulSoup(r.text, "html.parser")

    # Basic captcha / block-page detection (non-invasive)
    page_text = soup.get_text(" ", strip=True).lower()
    if "captcha" in page_text or "unusual traffic" in page_text or "why are you seeing this page" in page_text:
        logger.warning("Provider=duckduckgo appears to be blocking or requiring captcha for this query")
        raise httpx.HTTPError("DuckDuckGo captcha or block page detected")

    links: Set[str] = set()
    for a in soup.select(".result__a"):
        href = a.get("href")
        real = _resolve_ddg_redirect(href)
        if real and _is_valid_external(real):
            links.add(real)

    if not links:
        for a in soup.find_all("a"):
            href = a.get("href")
            real = _resolve_ddg_redirect(href)
            if real and _is_valid_external(real):
                links.add(real)

    logger.info("Provider=duckduckgo parsed %d links", len(links))
    return list(links)

def _resolve_ddg_redirect(href: str | None) -> str | None:
    if not href:
        return None
    # Direct external link
    if href.startswith("http") and "duckduckgo.com" not in href:
        return href
    # DDG redirect URLs, often /l/?uddg=...
    try:
        p = urlparse(href)
        if "duckduckgo.com" in p.netloc and p.path.startswith("/l/"):
            qs = parse_qs(p.query)
            uddg = qs.get("uddg", [None])[0]
            if uddg:
                return unquote(uddg)
    except Exception:
        return None
    return None

async def _search_bing_api(query: str, client: httpx.AsyncClient) -> List[str]:
    api_key = os.getenv("BING_API_KEY")
    if not api_key:
        logger.error("BING_API_KEY is not set")
        raise httpx.HTTPError("Missing BING_API_KEY")

    params = {
        "q": query,
        "count": 20,
        "responseFilter": "Webpages",
    }
    headers = {**HEADERS, "Ocp-Apim-Subscription-Key": api_key}
    url = "https://api.bing.microsoft.com/v7.0/search"
    logger.info("Provider=bing api fetching: %s", url)
    r = await client.get(url, params=params, headers=headers)
    data = r.json()
    links: List[str] = []
    for item in data.get("webPages", {}).get("value", []):
        href = item.get("url")
        if _is_valid_external(href):
            links.append(href)
    logger.info("Provider=bing parsed %d links", len(links))
    return links

async def _search_serpapi(query: str, client: httpx.AsyncClient) -> List[str]:
    api_key = os.getenv("SERPAPI_KEY")
    if not api_key:
        logger.error("SERPAPI_KEY is not set")
        raise httpx.HTTPError("Missing SERPAPI_KEY")

    params = {
        "q": query,
        "engine": "duckduckgo",
        "num": 20,
        "api_key": api_key,
    }
    url = "https://serpapi.com/search.json"
    logger.info("Provider=serpapi fetching: %s", url)
    r = await client.get(url, params=params, headers=HEADERS)
    data = r.json()
    links: List[str] = []
    for item in data.get("organic_results", []):
        href = item.get("link")
        if _is_valid_external(href):
            links.append(href)
    logger.info("Provider=serpapi parsed %d links", len(links))
    return links
