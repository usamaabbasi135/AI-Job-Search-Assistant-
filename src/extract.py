import fitz  # PyMuPDF: PDF reading / text extraction
import docx  # python-docx: read .docx files
from pathlib import Path # convenient, cross-platform path utilities

def extract_text_from_pdf(path: str) -> tuple[str, int]:
    """
    Extract all text from a PDF file.

    Args:
        path: Path to a .pdf file.

    Returns:
        (text, page_count):
          - text: all pages combined into a single string
          - page_count: total number of pages in the PDF
    """
    text = ""             # accumulator for all page text
    with fitz.open(path) as pdf: # open the PDF
        for page in pdf:      # iterate over each page
            text += page.get_text() # extract text for this page and append
        return text.strip(), len(pdf) # strip trailing whitespace; number of pages

def extract_text_from_docx(path: str) -> tuple[str, None]:
    """
    Extract all text from a Word (.docx) file.

    Args:
        path: Path to a .docx file.

    Returns:
        (text, None):
          - text: all non-empty paragraphs joined by newlines
          - None: page count is not defined for .docx (layout is fluid)
    """
    doc = docx.Document(path) # open the .docx
    # Join non-empty paragraphs with newlines to preserve some structure
    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return text.strip(), None

def extract_text(path: str) -> dict:
    """
    Auto-detect file type (PDF or DOCX) and extract text + basic metadata.

    Args:
        path: Path to a .pdf or .docx file.

    Returns:
        dict with:
          - "text": extracted text (str)
          - "pages": page count (int for PDF, None for DOCX)
          - "chars": character count of the extracted text (int)
    """
    file_path = Path(path)
    ext = file_path.suffix.lower() # get '.pdf' or '.docx'
    if ext == ".pdf":
        text, pages = extract_text_from_pdf(path)
    elif ext == ".docx":
        text, pages = extract_text_from_docx(path)
    else:
        # Guardrail for unsupported file types
        raise ValueError("Only .pdf and .docx supported for text extraction.")

    return {
        "text": text,
        "pages": pages,
        "chars": len(text)
    }
