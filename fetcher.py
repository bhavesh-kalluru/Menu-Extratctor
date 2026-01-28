from typing import Tuple, Optional
import requests
from bs4 import BeautifulSoup

from config import HTTP_TIMEOUT_SECS, USER_AGENT

def fetch_url_requests(url: str) -> Tuple[str, str]:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    r = requests.get(url, headers=headers, timeout=HTTP_TIMEOUT_SECS, allow_redirects=True)
    r.raise_for_status()
    return (r.url, r.text)

def fetch_url_playwright(url: str) -> Tuple[str, str]:
    """Render JS using Playwright Chromium. Requires: python -m playwright install chromium"""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent=USER_AGENT)
        page.goto(url, wait_until="networkidle", timeout=HTTP_TIMEOUT_SECS * 1000)
        html = page.content()
        final_url = page.url
        browser.close()
    return (final_url, html)

def html_to_visible_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text("\n")
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n".join(lines)

def wrap_with_markers(text: str) -> str:
    return f"BEGIN_CONTENT\n{text}\nEND_CONTENT"
