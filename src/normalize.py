from typing import Dict, Any, List
from schema import Profile
import re
from copy import deepcopy

def _norm_list(xs: List[str]) -> List[str]:
    """Normalize a list of strings: trim, lowercase, deduplicate (order-preserving)."""
    seen, out = set(), []
    for x in xs or []:
        s = (x or "").strip().lower()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out

def _ensure_list(value: Any) -> List[str]:
    """Coerce any value to a list of strings.

    Handles common LLM outputs:
      - None -> []
      - ["python", 123] -> ["python", "123"]
      - "python, SQL" -> ["python", "SQL"]
      - "python" -> ["python"]
    """
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    if isinstance(value, str) and "," in value:
        # Split comma-separated strings and trim spaces
        return [v.strip() for v in value.split(",")]
    # Wrap single values (e.g., "python" or 123)
    return [str(value)]


def _normalize_education_years(raw: Dict[str, Any]) -> None:
    """Normalize education[].year to an int when possible.

    Examples:
      "2018-2023" -> 2018
      "Spring 2020" -> 2020
      "N/A" -> None
    """
    edus = raw.get("education")
    if not isinstance(edus, list):
        return
    for item in edus:
        if not isinstance(item, dict):
            continue
        year = item.get("year")
        # Only sanitize string values; leave ints alone
        if isinstance(year, str):
            m = re.search(r"\b(\d{4})\b", year)
            item["year"] = int(m.group(1)) if m else None


def _ensure_locations(raw: Dict[str, Any]) -> None:
    """Ensure `locations` is a dict with keys `current` and `preferred`."""
    loc = raw.get("locations")
    if not isinstance(loc, dict):
        raw["locations"] = {"current": None, "preferred": []}
    else:
        raw["locations"].setdefault("current", None)
        raw["locations"].setdefault("preferred", [])

def normalize_profile(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Clean and validate an LLM-parsed resume profile.

    Steps:
      - Normalize skills/tools/industries lists (trim, lowercase, dedupe).
      - Trim key text fields (name, email, phone, title, summary).
      - Normalize education years when in string ranges.
      - Ensure locations has expected keys.
      - Validate with Pydantic Profile and return a clean dict.
    """
    # Work on a copy so we don't mutate the caller's dict
    raw = deepcopy(raw)

    # Coerce and normalize list-like fields
    raw["skills"] = _norm_list(_ensure_list(raw.get("skills", [])))
    raw["tools"] = _norm_list(_ensure_list(raw.get("tools", [])))
    raw["industries"] = _norm_list(_ensure_list(raw.get("industries", [])))

    # Trim selected text fields if present
    for k in ["name", "email", "phone", "title", "summary"]:
        if raw.get(k) is not None:
            raw[k] = str(raw[k]).strip()

    # Normalize tricky fields often returned inconsistently by LLMs
    _normalize_education_years(raw)
    _ensure_locations(raw)

    # Validate against the Pydantic schema and return a clean dict
    return Profile(**raw).model_dump()