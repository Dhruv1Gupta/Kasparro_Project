from dataclasses import dataclass
from pathlib import Path

try:
    import pymupdf  # PyMuPDF
except ImportError:  # pragma: no cover
    pymupdf = None

from .config import SUPPORTED_EXTENSIONS


@dataclass
class ResumeDocument:
    file_name: str
    raw_text: str
    ingest_errors: list[str]


def find_resume_files(directory: str | Path) -> list[Path]:
    root = Path(directory)
    if not root.exists():
        return []
    return sorted(p for p in root.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS)


def read_resume(path: str | Path) -> ResumeDocument:
    path = Path(path)
    errors: list[str] = []
    if pymupdf is None:
        return ResumeDocument(path.name, '', ['PyMuPDF is not installed'])
    try:
        with pymupdf.open(path) as doc:
            pages = []
            for page in doc:
                pages.append(page.get_text('text'))
            text = '\n'.join(pages).strip()
            if not text:
                errors.append('No extractable text found in PDF')
            return ResumeDocument(path.name, text, errors)
    except Exception as exc:
        return ResumeDocument(path.name, '', [f'Could not read PDF: {exc}'])
