# src/parse_llm.py
import os, json, re
from typing import Dict, Any
from dotenv import load_dotenv
from groq import Groq

SYSTEM = (
    "You are a precise resume parser. Extract the requested fields and return "
    "STRICT JSON only. If unknown, use null or []."
)

TEMPLATE = """
Extract this JSON structure:

{{
  "name": null,
  "email": null,
  "phone": null,
  "title": null,
  "years_experience": 0,
  "skills": [],
  "tools": [],
  "industries": [],
  "education": [{{"degree":null, "institution":null, "year": null}}],
  "locations": {{"current": null, "preferred": []}},
  "summary": null
}}

Rules:
- Lowercase + deduplicate skills/tools/industries.
- JSON only. No backticks. No extra text.

RESUME_TEXT:
---
{resume_text}
---
"""

def _truncate(text: str, max_chars: int = 12000) -> str:
    return text[:max_chars]

def _to_json(text: str) -> Dict[str, Any]:
    # strip code fences if the model adds them
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    return json.loads(t)

def llm_parse_profile(resume_text: str) -> Dict[str, Any]:
    load_dotenv()
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    prompt = TEMPLATE.format(resume_text=_truncate(resume_text))

    resp = client.chat.completions.create(
        model="llama3-70b-8192",       # good quality; you can use "mixtral-8x7b-32768" too
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt},
        ],
    )
    content = resp.choices[0].message.content or ""
    return _to_json(content)
