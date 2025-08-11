import hashlib, os, re, shutil
from pathlib import Path

# Destination folder for stored resumes (inside the project)
DEST_DIR = Path("resumes/raw")


def _ensure_dirs():
    """Create the destination directory if it doesn't exist."""
    DEST_DIR.mkdir(parents=True, exist_ok=True)

def _sha256(path: Path) -> str:
    """Compute a SHA-256 hash of a file's contents (chunked to handle large files)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        # Read 8 KB at a time until EOF (b"")
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def _slug(name: str) -> str:
    """Make a filename-safe, lowercase slug (keep letters, digits, dot, underscore, hyphen)."""
    name = name.strip().lower()

    # Replace disallowed chars with a single hyphen
    name = re.sub(r"[^a-z0-9._-]+", "-", name)

    # Collapse multiple hyphens and trim at ends
    return re.sub(r"-+", "-", name).strip("-")

def save_resume_file(src_path: str) -> dict:
    """
    Copy a resume (.pdf/.docx) into `resumes/raw/` using a safe, unique name.

    Args:
        src_path: Full (or relative) path to a .pdf or .docx file.

    Returns:
        Dict with:
          - original_name: user's original filename
          - stored_path: final path within the project (resumes/raw/...)
          - size_bytes: file size in bytes
          - sha256: content hash (used for deduplication)

    Raises:
        FileNotFoundError: if src_path does not exist
        ValueError: if file extension is not .pdf or .docx
    """
    _ensure_dirs()

    # Convert to absolute path; expand ~; normalize
    src = Path(src_path).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"File not found: {src}")

    # Allow only supported types for MVP
    ext = src.suffix.lower()
    if ext not in {".pdf", ".docx"}:
        raise ValueError("Only .pdf and .docx files are supported.")

    # Hash the file contents to detect duplicates regardless of name
    file_hash = _sha256(src)

    # Build a readable + unique destination name
    dst_name = f"{_slug(src.stem)}-{file_hash[:8]}{ext}"
    dst = DEST_DIR / dst_name

    # If an identical file was already stored, don't copy again
    if not dst.exists():  # avoid duplicate copies
        shutil.copy2(src, dst) # copy with metadata when possible
        

    return {
        "original_name": src.name,
        "stored_path": str(dst.as_posix()),
        "size_bytes": dst.stat().st_size,
        "sha256": file_hash,
    }
