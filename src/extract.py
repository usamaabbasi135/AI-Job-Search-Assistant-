import fitz  # PyMuPDF
import docx
from pathlib import Path

def extract_text_from_pdf(path: str) -> tuple[str, int]:
    """
    Extract all text from a PDF, return (text, page_count).
    """
    pdf = fitz.open(path)
    text = ""
    for page in pdf:
        text += page.get_text()
    return text.strip(), len(pdf)

def extract_text_from_docx(path: str) -> tuple[str, None]:
    """
    Extract all text from a DOCX, return (text, None for pages).
    """
    doc = docx.Document(path)
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return text.strip(), None

def extract_text(path: str) -> dict:
    """
    Auto-detect PDF or DOCX, return dict with text and metadata.
    """
    file_path = Path(path)
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        text, pages = extract_text_from_pdf(path)
    elif ext == ".docx":
        text, pages = extract_text_from_docx(path)
    else:
        raise ValueError("Only .pdf and .docx supported for text extraction.")

    return {
        "text": text,
        "pages": pages,
        "chars": len(text)
    }
