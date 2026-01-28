import json
from typing import Any, Dict

MENU_NOT_FOUND_OBJ = {"error": "MENU_NOT_FOUND", "items": []}
URL_NOT_FOUND_OBJ = {"error": "URL_NOT_FOUND", "url": None, "urls": []}

def _find_first_json_object(text: str) -> str:
    start = text.find("{")
    if start == -1:
        return ""
    candidate = text[start:].strip()
    try:
        json.loads(candidate)
        return candidate
    except Exception:
        pass
    for end in range(len(candidate), 1, -1):
        chunk = candidate[:end].strip()
        try:
            json.loads(chunk)
            return chunk
        except Exception:
            continue
    return ""

def postprocess_strict_json(text: str, kind: str = "menu") -> Dict[str, Any]:
    if not text or not text.strip():
        return {"error":"MENU_NOT_FOUND","items":[]} if kind == "menu" else {"error":"URL_NOT_FOUND","url":None,"urls":[]}

    json_str = _find_first_json_object(text)
    if not json_str:
        return {"error":"MENU_NOT_FOUND","items":[]} if kind == "menu" else {"error":"URL_NOT_FOUND","url":None,"urls":[]}

    try:
        obj = json.loads(json_str)
    except Exception:
        return {"error":"MENU_NOT_FOUND","items":[]} if kind == "menu" else {"error":"URL_NOT_FOUND","url":None,"urls":[]}

    if kind == "discover":
        if not isinstance(obj, dict):
            return {"error":"URL_NOT_FOUND","url":None,"urls":[]}
        if "urls" not in obj or not isinstance(obj["urls"], list):
            obj["urls"] = []
        if "url" not in obj:
            obj["url"] = None
        if "error" not in obj:
            obj["error"] = None
        if obj["error"] not in (None, "URL_NOT_FOUND"):
            obj["error"] = None
        obj["urls"] = [u for u in obj["urls"] if isinstance(u, str) and u.strip()]
        if not (isinstance(obj["url"], str) and obj["url"].strip()):
            obj["url"] = obj["urls"][0] if obj["urls"] else None
        if not obj["url"]:
            return {"error":"URL_NOT_FOUND","url":None,"urls":[]}
        return {"error": None, "url": obj["url"], "urls": obj["urls"]}

    # menu
    if not isinstance(obj, dict) or "items" not in obj or not isinstance(obj["items"], list):
        return {"error":"MENU_NOT_FOUND","items":[]}
    if "error" not in obj:
        obj["error"] = None

    normalized_items = []
    for it in obj["items"]:
        if not isinstance(it, dict):
            continue
        normalized_items.append({
            "name": it.get("name", None),
            "price": it.get("price", None),
            "description": it.get("description", None),
            "section": it.get("section", None),
        })

    # Deduplicate
    seen = set()
    deduped = []
    for it in normalized_items:
        key = (
            (it.get("name") or "").strip(),
            (it.get("price") or "").strip(),
            (it.get("description") or "").strip(),
            (it.get("section") or "").strip(),
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(it)

    if not deduped:
        return {"error":"MENU_NOT_FOUND","items":[]}
    return {"error": None, "items": deduped}

def trim_text(s: str, max_chars: int) -> str:
    if not s:
        return ""
    if len(s) <= max_chars:
        return s
    # Keep head + tail (tail sometimes has footer links; but keep a bit)
    head = s[: int(max_chars * 0.85)]
    tail = s[- int(max_chars * 0.15):]
    return head + "\n...\n" + tail
