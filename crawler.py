from typing import List, Tuple, Set
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

from config import MAX_CRAWL_PAGES, MAX_CRAWL_CHARS
from fetcher import fetch_url_requests, fetch_url_playwright, html_to_visible_text
from utils import trim_text

def _is_same_site(base_url: str, candidate: str) -> bool:
    try:
        b = urlparse(base_url)
        c = urlparse(candidate)
        return (b.scheme in ("http","https") and c.scheme in ("http","https")
                and b.netloc == c.netloc)
    except Exception:
        return False

def _looks_like_menu_item_link(href: str) -> bool:
    h = href.lower()
    # Very lightweight heuristics
    keywords = ["menu", "product", "food", "drink", "beverage", "item", "nutrition"]
    return any(k in h for k in keywords) and not h.endswith((".pdf",".jpg",".png",".svg",".webp"))

def discover_links(html: str, base_url: str) -> List[str]:
    soup = BeautifulSoup(html, "lxml")
    urls = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href:
            continue
        full = urljoin(base_url, href)
        if _looks_like_menu_item_link(full) and _is_same_site(base_url, full):
            urls.append(full.split("#")[0])
    # de-dupe preserving order
    seen = set()
    out = []
    for u in urls:
        if u in seen:
            continue
        seen.add(u)
        out.append(u)
    return out

def crawl_pages(start_url: str, start_html: str, fetch_mode: str = "requests") -> str:
    """Crawl a menu hub + linked pages on same domain, returning concatenated visible text."""
    links = discover_links(start_html, start_url)
    # Keep start page first
    to_fetch = [start_url] + links[: max(0, MAX_CRAWL_PAGES - 1)]

    fetched: Set[str] = set()
    chunks: List[str] = []

    fetch_fn = fetch_url_requests if fetch_mode == "requests" else fetch_url_playwright

    for u in to_fetch:
        if u in fetched:
            continue
        fetched.add(u)
        try:
            final_url, html = fetch_fn(u)
            text = html_to_visible_text(html)
            if text:
                chunks.append(f"=== PAGE: {final_url} ===\n" + text)
        except Exception:
            continue

        # Stop if too big
        joined_len = sum(len(c) for c in chunks)
        if joined_len >= MAX_CRAWL_CHARS:
            break

    big_text = "\n\n".join(chunks)
    return trim_text(big_text, MAX_CRAWL_CHARS)
