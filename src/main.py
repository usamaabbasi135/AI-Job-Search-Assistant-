from extract import extract_text
from parse_llm import llm_parse_profile
from normalize import normalize_profile
from storage import save_profile, get_latest_profile

PATH = "resumes/raw/data-analyst-resume-910f8fbc.pdf"  

info = extract_text(PATH)
raw = llm_parse_profile(info["text"])
profile = normalize_profile(raw)

pid = save_profile(profile)         # should return an int id
latest = get_latest_profile()

print("Saved profile_id:", pid)
print("Latest profile (name, email, skills):", latest["name"], latest["email"], latest["skills"][:5])
