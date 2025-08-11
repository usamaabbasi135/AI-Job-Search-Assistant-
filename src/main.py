from extract import extract_text
from parse_llm import llm_parse_profile
from normalize import normalize_profile

# use the stored file path you already got
RESUME_PATH = "resumes/raw/data-analyst-resume-32430af3.docx"

info = extract_text(RESUME_PATH)
raw = llm_parse_profile(info["text"])
profile = normalize_profile(raw)
print(profile)  # quick check
