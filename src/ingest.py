# src/ingest.py
import hashlib, os, re, shutil
from pathlib import Path

DEST_DIR = Path("resumes/raw")

def _ensure_dirs():
    DEST_DIR.mkdir(parents=True, exist_ok=True)

def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def _slug(name: str) -> str:
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9._-]+", "-", name)
    return re.sub(r"-+", "-", name).strip("-")

def save_resume_file(src_path: str) -> dict:
    """
    Copy a resume (.pdf/.docx) from user-provided path into resumes/raw
    with a safe, hashed filename. Returns metadata.
    """
    _ensure_dirs()

    src = Path(src_path).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"File not found: {src}")

    ext = src.suffix.lower()
    if ext not in {".pdf", ".docx"}:
        raise ValueError("Only .pdf and .docx files are supported.")

    file_hash = _sha256(src)
    dst_name = f"{_slug(src.stem)}-{file_hash[:8]}{ext}"
    dst = DEST_DIR / dst_name

    if not dst.exists():  # avoid duplicate copies
        shutil.copy2(src, dst)

    return {
        "original_name": src.name,
        "stored_path": str(dst.as_posix()),
        "size_bytes": dst.stat().st_size,
        "sha256": file_hash,
    }
