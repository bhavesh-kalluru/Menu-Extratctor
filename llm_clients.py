from typing import Dict, Any, Optional
from openai import OpenAI

from config import OPENAI_API_KEY, OPENAI_MODEL, PERPLEXITY_API_KEY, PERPLEXITY_BASE_URL, PERPLEXITY_MODEL
from prompts import SYSTEM_PROMPT_EXTRACT, build_extract_user_prompt
from utils import postprocess_strict_json

def extract_with_openai(restaurant_name: str, content: str, model: Optional[str] = None) -> Dict[str, Any]:
    if not OPENAI_API_KEY:
        return {"error": "OPENAI_API_KEY_MISSING", "items": []}

    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.responses.create(
        model=model or OPENAI_MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT_EXTRACT},
            {"role": "user", "content": build_extract_user_prompt(restaurant_name, content)},
        ],
        text={"format": {"type": "text"}}
    )
    text = resp.output_text or ""
    return postprocess_strict_json(text, kind="menu")

def extract_with_perplexity(restaurant_name: str, content: str, model: Optional[str] = None) -> Dict[str, Any]:
    if not PERPLEXITY_API_KEY:
        return {"error": "PERPLEXITY_API_KEY_MISSING", "items": []}

    client = OpenAI(api_key=PERPLEXITY_API_KEY, base_url=PERPLEXITY_BASE_URL)
    resp = client.chat.completions.create(
        model=model or PERPLEXITY_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_EXTRACT},
            {"role": "user", "content": build_extract_user_prompt(restaurant_name, content)},
        ],
        temperature=0,
    )
    text = (resp.choices[0].message.content or "") if resp.choices else ""
    return postprocess_strict_json(text, kind="menu")
