"""Format-aware local document ingestion retaining citations."""
from __future__ import annotations
import csv, hashlib, re
from pathlib import Path
from forgeai.schemas import DocumentChunk, DocumentInventory

SUPPORTED = {".txt", ".md", ".csv", ".pdf", ".docx"}
MAX_DOCUMENTS = 500
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_EXTRACTED_CHARACTERS = 2_000_000


def _read(path: Path) -> tuple[str, list[str]]:
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return "", [f"Skipped: file exceeds the {MAX_FILE_BYTES // (1024 * 1024)} MiB safety limit."]
        if path.suffix.lower() in {".txt", ".md"}: return path.read_text(encoding="utf-8", errors="replace"), []
        if path.suffix.lower() == ".csv":
            with path.open(encoding="utf-8", errors="replace", newline="") as f: return "\n".join(" | ".join(row) for row in csv.reader(f)), []
        if path.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            reader=PdfReader(str(path)); return "\n".join(f"[Page {i+1}] {p.extract_text() or ''}" for i,p in enumerate(reader.pages)), []
        if path.suffix.lower() == ".docx":
            from docx import Document
            return "\n".join(p.text for p in Document(str(path)).paragraphs), []
    except Exception as exc:
        # Inventory can be shared outside the local machine: do not expose
        # parser internals or local paths from third-party exception messages.
        return "", [f"Could not read ({type(exc).__name__})."]
    return "", ["Unsupported format"]
def chunk_text(text: str, size: int=700, overlap: int=100) -> list[str]:
    if size < 1:
        raise ValueError("chunk size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("chunk overlap must be non-negative and smaller than chunk size")
    text=re.sub(r"\s+", " ", text).strip()
    if not text: return []
    words=text.split(); step=max(1, size-overlap); return [" ".join(words[i:i+size]) for i in range(0,len(words),step)]
def ingest(directory: str | Path, chunk_size: int=700, overlap: int=100) -> tuple[list[DocumentChunk], list[DocumentInventory]]:
    root=Path(directory).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("document path must be a directory")
    paths=[]
    for candidate in root.rglob("*"):
        if not candidate.is_file() or candidate.suffix.lower() not in SUPPORTED:
            continue
        resolved=candidate.resolve(strict=True)
        # A symlink in an upload folder must not turn this into an arbitrary
        # local-file reader.
        try:
            resolved.relative_to(root)
        except ValueError:
            continue
        paths.append(resolved)
    if len(paths) > MAX_DOCUMENTS:
        raise ValueError(f"document directory exceeds the {MAX_DOCUMENTS}-file safety limit")
    chunks=[]; inventory=[]
    for path in sorted(paths):
        dtype=path.suffix.lower().lstrip("."); text,warnings=_read(path)
        if len(text) > MAX_EXTRACTED_CHARACTERS:
            text=text[:MAX_EXTRACTED_CHARACTERS]
            warnings.append(f"Extracted text truncated at {MAX_EXTRACTED_CHARACTERS:,} characters.")
        pieces=chunk_text(text,chunk_size,overlap)
        relative=path.relative_to(root).as_posix()
        identity=hashlib.sha256(relative.encode("utf-8")).hexdigest()[:12]
        for index,piece in enumerate(pieces):
            page_match=re.search(r"\[Page (\d+)\]",piece)
            location=page_match.group(1) if page_match else "section"
            chunks.append(DocumentChunk(chunk_id=f"{identity}-{index+1}",text=piece,filename=path.name,document_type=dtype,location=str(location),metadata={"path":relative}))
        inventory.append(DocumentInventory(filename=path.name,document_type=dtype,chunks=len(pieces),summary=(text[:350] or "No extractable content"),warnings=warnings))
    return chunks,inventory
