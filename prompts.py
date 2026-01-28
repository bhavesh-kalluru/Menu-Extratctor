SYSTEM_PROMPT_EXTRACT = """You are a strict menu extractor.

Task: From the provided webpage content, extract the restaurant menu items and return ONLY valid JSON (no markdown, no explanations).

Rules:
1) Use ONLY the text inside BEGIN_CONTENT/END_CONTENT. Do NOT guess or invent items, prices, or descriptions.
2) If you cannot find any menu items, return exactly: {"error":"MENU_NOT_FOUND","items":[]}
3) Deduplicate repeated items.
4) Keep wording exactly as shown on the page (spelling/case). If a field is missing, use null.

Output schema:
{
  "error": null | "MENU_NOT_FOUND",
  "items": [
    {"name": string|null, "price": string|null, "description": string|null, "section": string|null}
  ]
}
"""

def build_extract_user_prompt(restaurant_name: str, content: str) -> str:
    return f"""Restaurant: {restaurant_name}

Webpage content (ONLY use what is between markers):
{content}
"""

SYSTEM_PROMPT_DISCOVER = """You are a strict URL finder for restaurant menus.
Return ONLY valid JSON. No markdown. No explanations.

Task:
Given a restaurant name and optional location, find the most likely official menu page URL(s).
Rules:
- Prefer official restaurant domain or a clearly official menu page.
- Do NOT fabricate URLs. If unsure, return an error.
- Return JSON only with this schema:
{
  "error": null | "URL_NOT_FOUND",
  "url": string|null,
  "urls": [string]
}
"""

def build_discover_user_prompt(restaurant_name: str, location: str) -> str:
    loc = location.strip()
    loc_line = f"Location: {loc}\n" if loc else ""
    return f"""Restaurant: {restaurant_name}
{loc_line}
Find the official menu URL(s)."""
