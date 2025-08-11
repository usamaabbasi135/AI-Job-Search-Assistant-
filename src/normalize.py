from typing import Dict, Any, List
from schema import Profile

def _norm_list(xs: List[str]) -> List[str]:
    seen, out = set(), []
    for x in xs or []:
        s = (x or "").strip().lower()
        if s and s not in seen:
            seen.add(s); out.append(s)
    return out

def normalize_profile(raw: Dict[str, Any]) -> Dict[str, Any]:
    raw["skills"] = _norm_list(raw.get("skills", []))
    raw["tools"] = _norm_list(raw.get("tools", []))
    raw["industries"] = _norm_list(raw.get("industries", []))
    # keep phone/email/title/summary trimmed
    for k in ["name","email","phone","title","summary"]:
        if raw.get(k) is not None:
            raw[k] = str(raw[k]).strip()
    # validate with Pydantic -> returns a clean dict
    return Profile(**raw).model_dump()
