"""Format-aware local document ingestion retaining citations."""
from __future__ import annotations
import csv, re
from pathlib import Path
from forgeai.schemas import DocumentChunk, DocumentInventory

SUPPORTED = {".txt", ".md", ".csv", ".pdf", ".docx"}
def _read(path: Path) -> tuple[str, list[str]]:
    try:
        if path.suffix.lower() in {".txt", ".md"}: return path.read_text(encoding="utf-8", errors="replace"), []
        if path.suffix.lower() == ".csv":
            with path.open(encoding="utf-8", errors="replace", newline="") as f: return "\n".join(" | ".join(row) for row in csv.reader(f)), []
        if path.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            reader=PdfReader(str(path)); return "\n".join(f"[Page {i+1}] {p.extract_text() or ''}" for i,p in enumerate(reader.pages)), []
        if path.suffix.lower() == ".docx":
            from docx import Document
            return "\n".join(p.text for p in Document(str(path)).paragraphs), []
    except Exception as exc: return "", [f"Could not read: {exc}"]
    return "", ["Unsupported format"]
def chunk_text(text: str, size: int=700, overlap: int=100) -> list[str]:
    text=re.sub(r"\s+", " ", text).strip()
    if not text: return []
    words=text.split(); step=max(1, size-overlap); return [" ".join(words[i:i+size]) for i in range(0,len(words),step)]
def ingest(directory: str | Path, chunk_size: int=700, overlap: int=100) -> tuple[list[DocumentChunk], list[DocumentInventory]]:
    root=Path(directory); chunks=[]; inventory=[]
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        dtype=path.suffix.lower().lstrip("."); text,warnings=_read(path)
        pieces=chunk_text(text,chunk_size,overlap)
        for index,piece in enumerate(pieces):
            page_match=re.search(r"\[Page (\d+)\]",piece)
            location=page_match.group(1) if page_match else "section"
            chunks.append(DocumentChunk(chunk_id=f"{path.stem}-{index+1}",text=piece,filename=path.name,document_type=dtype,location=str(location),metadata={"path":str(path)}))
        inventory.append(DocumentInventory(filename=path.name,document_type=dtype,chunks=len(pieces),summary=(text[:350] or "No extractable content"),warnings=warnings))
    return chunks,inventory
