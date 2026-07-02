from io import BytesIO
from pathlib import Path
from typing import BinaryIO


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


def read_text_file(path: str | Path) -> str:
    """Read a UTF-8 text file with a Windows-friendly fallback encoding."""
    file_path = Path(path)
    try:
        return file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return file_path.read_text(encoding="cp1252")


def _decode_txt(file_bytes: bytes) -> str:
    """Decode plain text bytes using common encodings."""
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("cp1252", errors="replace")


def _extract_pdf_text(file_bytes: bytes) -> str:
    """Extract text from a PDF file using pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("PDF parsing requires pypdf. Install requirements.txt and try again.") from exc

    reader = PdfReader(BytesIO(file_bytes))
    page_text = []
    for page in reader.pages:
        page_text.append(page.extract_text() or "")
    return "\n".join(page_text).strip()


def _extract_docx_text(file_bytes: bytes) -> str:
    """Extract paragraph and table text from a DOCX file using python-docx."""
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("DOCX parsing requires python-docx. Install requirements.txt and try again.") from exc

    document = Document(BytesIO(file_bytes))
    text_parts = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]

    for table in document.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                text_parts.append(row_text)

    return "\n".join(text_parts).strip()


def load_text_from_bytes(file_name: str, file_bytes: bytes) -> str:
    """Load text from TXT, PDF, or DOCX bytes."""
    extension = Path(file_name).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(f"Unsupported file type '{extension}'. Use one of: {supported}.")

    if extension == ".txt":
        return _decode_txt(file_bytes).strip()
    if extension == ".pdf":
        return _extract_pdf_text(file_bytes)
    if extension == ".docx":
        return _extract_docx_text(file_bytes)

    raise ValueError(f"Unsupported file type '{extension}'.")


def load_uploaded_resume(uploaded_file: BinaryIO) -> tuple[str, str | None]:
    """Return parsed upload text and an optional user-facing error message."""
    try:
        file_bytes = uploaded_file.getvalue()
        text = load_text_from_bytes(uploaded_file.name, file_bytes)
        if not text.strip():
            return "", "The file was parsed, but no readable text was found. Paste the resume text instead."
        return text, None
    except Exception as exc:
        return "", f"Could not parse '{uploaded_file.name}': {exc}"
