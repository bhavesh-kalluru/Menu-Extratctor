# Streamlit Menu Extractor v3 (Auto-fetch + UI shows items, not URLs)

This version addresses two common problems:
1) **You want the UI to show menu items directly** → done (URL is hidden by default; optional debug toggle).
2) Some menu pages (e.g., large chains) are **heavily JavaScript-rendered** → `requests` may fetch an empty shell.
   - v3 adds **Playwright (headless browser)** fetch mode to render JavaScript.
   - v3 also adds **optional crawling**: if the menu page is a hub of item links, it can fetch item pages too.

Flow:
- Discover menu URL with **Perplexity** (web search)
- Fetch page with:
  - Requests (fast), OR
  - Playwright (renders JS)
- Convert to visible text, wrap with `BEGIN_CONTENT/END_CONTENT`
- Extract strict menu JSON with **OpenAI** or **Perplexity**
- Display items as cards + filters; download JSON

## Setup
```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt

export OPENAI_API_KEY="..."
export PERPLEXITY_API_KEY="..."

# If you want JS-rendered fetch:
python -m playwright install chromium

streamlit run app.py
```

## Notes
- URL is hidden by default. Turn on “Debug: show source URL” if you want it.
- Crawling is limited (default 25 pages) to keep it fast and safe.
