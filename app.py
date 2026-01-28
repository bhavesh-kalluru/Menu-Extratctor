import json
import streamlit as st

from discover import discover_menu_url_with_perplexity
from fetcher import fetch_url_requests, fetch_url_playwright, html_to_visible_text, wrap_with_markers
from crawler import crawl_pages
from llm_clients import extract_with_openai, extract_with_perplexity
from utils import MENU_NOT_FOUND_OBJ

st.set_page_config(page_title="Menu Extractor (Auto-fetch)", page_icon="🍽️", layout="wide")

# --- Eye-catching style ---
st.markdown("""
<style>
.block-container { padding-top: 1.2rem; padding-bottom: 2.5rem; }
h1, h2, h3 { letter-spacing: -0.02em; }
.card {
  border: 1px solid rgba(49,51,63,0.2);
  border-radius: 18px;
  padding: 16px 16px;
  background: rgba(255,255,255,0.03);
}
.small-muted { opacity: 0.75; font-size: 0.9rem; }
.pill {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid rgba(49,51,63,0.2);
  margin-right: 6px;
  font-size: 0.85rem;
}
</style>
""", unsafe_allow_html=True)

st.title("🍽️ Auto-Fetch Strict Menu Extractor ")
st.caption("Restaurant name → discover menu URL (Perplexity) → fetch webpage (Requests/Playwright) → extract strict JSON (OpenAI/Perplexity).")

with st.sidebar:
    st.header("⚙️ Settings")

    extractor_provider = st.radio("Extractor Provider", ["OpenAI", "Perplexity"], index=0)
    fetch_mode = st.radio("Fetch mode", ["Requests (fast)", "Playwright (renders JS)"], index=0)
    deep_crawl = st.toggle("Deep crawl linked pages (if needed)", value=True)
    show_debug = st.toggle("Debug: show source URL + fetched text", value=False)
    show_raw_json = st.toggle("Show raw JSON", value=True)

colA, colB = st.columns([1, 1], gap="large")

with colA:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    restaurant_name = st.text_input("Restaurant name", value="", placeholder="e.g., McDonald's")
    location = st.text_input("Location", value="", placeholder="e.g., Schaumburg, IL")
    st.divider()
    mode = st.radio("Mode", ["Auto-discover URL", "Manual URL", "Paste HTML/Text"], index=0)

    manual_url = ""
    pasted = ""
    if mode == "Manual URL":
        manual_url = st.text_input("Menu page URL", value="", placeholder="https://...")
    elif mode == "Paste HTML/Text":
        pasted = st.text_area("Paste webpage HTML/text", height=260, placeholder="<html>...</html>")

    run_btn = st.button("✨ Fetch & Extract", type="primary", use_container_width=True)
    st.markdown('<div class="small-muted">If a site is JS-heavy, choose Playwright. If extraction fails, enable Deep crawl.</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with colB:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Menu Items")
    result_placeholder = st.empty()
    st.markdown("</div>", unsafe_allow_html=True)

def extract(restaurant: str, content_marked: str):
    if extractor_provider == "OpenAI":
        return extract_with_openai(restaurant, content_marked)
    return extract_with_perplexity(restaurant, content_marked)

def render_result(result: dict):
    if result.get("error") == "MENU_NOT_FOUND" or not result.get("items"):
        st.warning("No menu items found (MENU_NOT_FOUND). Try Playwright fetch mode and/or Deep crawl.")
        if show_raw_json:
            st.code(json.dumps(result, indent=2, ensure_ascii=False), language="json")
        return

    items = result["items"]
    sections = sorted({(it.get("section") or "").strip() for it in items if (it.get("section") or "").strip()})
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        section_filter = st.selectbox("Section", ["All"] + sections)
    with c2:
        has_price = st.checkbox("Only priced items", value=False)
    with c3:
        q = st.text_input("Search", value="", placeholder="Search item name/description")

    filtered = []
    for it in items:
        if section_filter != "All" and (it.get("section") or "").strip() != section_filter:
            continue
        if has_price and not (it.get("price") or "").strip():
            continue
        blob = f"{it.get('name') or ''} {it.get('description') or ''}".lower()
        if q.strip() and q.lower().strip() not in blob:
            continue
        filtered.append(it)

    st.write(f"**{len(filtered)}** items shown (out of {len(items)})." )

    for it in filtered:
        name = it.get("name")
        price = it.get("price")
        desc = it.get("description")
        section = it.get("section")

        pills = []
        if section: pills.append(f'<span class="pill">{section}</span>')
        if price: pills.append(f'<span class="pill">{price}</span>')
        pills_html = " ".join(pills) if pills else ""

        st.markdown(f"""
<div class="card" style="margin-top: 10px;">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;">
    <div style="flex:1;">
      <div style="font-size:1.05rem;font-weight:700;">{name or "null"}</div>
      <div class="small-muted">{desc if desc else ""}</div>
    </div>
    <div style="white-space:nowrap;">{pills_html}</div>
  </div>
</div>
""", unsafe_allow_html=True)

    if show_raw_json:
        st.divider()
        st.code(json.dumps(result, indent=2, ensure_ascii=False), language="json")

    st.download_button(
        "⬇️ Download JSON",
        data=json.dumps(result, ensure_ascii=False, indent=2).encode("utf-8"),
        file_name=f"{(restaurant_name or 'menu').strip().replace(' ', '_')}_menu.json",
        mime="application/json",
        use_container_width=True
    )

def fetch_and_prepare(url: str, use_playwright: bool):
    fetch_fn = fetch_url_playwright if use_playwright else fetch_url_requests
    final_url, html = fetch_fn(url)
    visible = html_to_visible_text(html)
    return final_url, html, visible

if run_btn:
    if not restaurant_name.strip():
        result_placeholder.error("Please enter a restaurant name.")
    else:
        use_playwright = (fetch_mode == "Playwright (renders JS)")
        with st.spinner("Working..."):
            try:
                final_url = None
                html = None
                visible = None

                if mode == "Paste HTML/Text":
                    if not pasted.strip():
                        result_placeholder.error("Please paste HTML/text.")
                        st.stop()
                    # If already marked, keep; else normalize into visible text and wrap.
                    if "BEGIN_CONTENT" in pasted and "END_CONTENT" in pasted:
                        marked = pasted.strip()
                    else:
                        visible = html_to_visible_text(pasted)
                        marked = wrap_with_markers(visible)

                else:
                    if mode == "Manual URL":
                        url = manual_url.strip()
                        if not url:
                            result_placeholder.error("Please enter a URL.")
                            st.stop()
                    else:
                        disc = discover_menu_url_with_perplexity(restaurant_name.strip(), location.strip())
                        if disc.get("error") == "URL_NOT_FOUND" or not disc.get("url"):
                            result_placeholder.error("Could not discover an official menu URL (URL_NOT_FOUND). Try Manual URL.")
                            st.stop()
                        url = disc["url"]

                    final_url, html, visible = fetch_and_prepare(url, use_playwright)

                    # If content is thin / JS shell, try crawling pages for more text
                    combined_text = visible
                    if deep_crawl and html:
                        crawled = crawl_pages(final_url, html, fetch_mode=("playwright" if use_playwright else "requests"))
                        if crawled and len(crawled) > len(combined_text or ""):
                            combined_text = crawled

                    marked = wrap_with_markers(combined_text or "")

                result = extract(restaurant_name.strip(), marked)

                with result_placeholder.container():
                    if show_debug:
                        if final_url:
                            st.write(f"Source URL: {final_url}")
                        if visible is not None:
                            st.write("Fetched text preview:")
                            st.code((visible or "")[0:4000])
                    # Show items (URL hidden by default)
                    render_result(result)

            except Exception as e:
                with result_placeholder.container():
                    st.error(f"Fetch/Extract failed: {e}")
                    st.code(json.dumps(MENU_NOT_FOUND_OBJ, indent=2), language="json")
else:
    with result_placeholder.container():
        st.info("Enter a restaurant name, then Fetch & Extract. Items will display here.")
        st.code(json.dumps(MENU_NOT_FOUND_OBJ, indent=2), language="json")
