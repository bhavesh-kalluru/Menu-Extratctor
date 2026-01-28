from typing import Dict, Any, Optional
from openai import OpenAI

from config import PERPLEXITY_API_KEY, PERPLEXITY_BASE_URL, PERPLEXITY_MODEL
from prompts import SYSTEM_PROMPT_DISCOVER, build_discover_user_prompt
from utils import postprocess_strict_json, URL_NOT_FOUND_OBJ

def discover_menu_url_with_perplexity(restaurant_name: str, location: str = "", model: Optional[str] = None) -> Dict[str, Any]:
    if not PERPLEXITY_API_KEY:
        return {"error": "PERPLEXITY_API_KEY_MISSING", "url": None, "urls": []}

    client = OpenAI(api_key=PERPLEXITY_API_KEY, base_url=PERPLEXITY_BASE_URL)
    resp = client.chat.completions.create(
        model=model or PERPLEXITY_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_DISCOVER},
            {"role": "user", "content": build_discover_user_prompt(restaurant_name, location)},
        ],
        temperature=0,
    )
    text = (resp.choices[0].message.content or "") if resp.choices else ""
    result = postprocess_strict_json(text, kind="discover")
    if result.get("error") == "URL_NOT_FOUND" or not result.get("url"):
        return dict(URL_NOT_FOUND_OBJ)
    return result
