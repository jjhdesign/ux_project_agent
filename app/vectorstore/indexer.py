import io
import json
import os
from pathlib import Path

from app.vectorstore.chroma_store import add_documents, get_vectorstore

RAW_ROOT = Path(__file__).parent.parent.parent / "data" / "raw"
STATE_FILE = Path(__file__).parent.parent.parent / "data" / "index_state.json"

FOLDER_MAP: dict[str, str] = {
    "competitions": "competition",
    "job_postings": "job",
    "guidelines": "guidelines",
}

SUPPORTED = {".txt", ".md", ".pdf"}


def _extract_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        import pypdf
        reader = pypdf.PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def _load_state() -> dict[str, float]:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def _save_state(state: dict[str, float]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _already_indexed(vs, source: str) -> bool:
    try:
        result = vs._collection.get(where={"source": source}, limit=1)
        return len(result["ids"]) > 0
    except Exception:
        return False


def scan_and_index() -> dict[str, int]:
    state = _load_state()
    new_counts: dict[str, int] = {}

    for folder_name, category in FOLDER_MAP.items():
        folder = RAW_ROOT / folder_name
        if not folder.exists():
            continue

        for file in folder.iterdir():
            if file.suffix.lower() not in SUPPORTED:
                continue

            key = str(file.resolve())
            mtime = file.stat().st_mtime

            if state.get(key) == mtime:
                continue

            try:
                content = _extract_text(file)
            except Exception:
                continue

            chunks = [content[i : i + 800] for i in range(0, len(content), 800)]
            if not chunks:
                continue

            metadatas = [
                {"source": file.name, "category": category, "folder": folder_name}
            ] * len(chunks)
            add_documents(chunks, metadatas)

            state[key] = mtime
            new_counts[category] = new_counts.get(category, 0) + len(chunks)

    _save_state(state)
    return new_counts


def scan_summary() -> dict:
    state = _load_state()
    counts: dict[str, int] = {}
    for folder_name, category in FOLDER_MAP.items():
        folder = RAW_ROOT / folder_name
        if not folder.exists():
            continue
        tracked = sum(
            1 for f in folder.iterdir()
            if f.suffix.lower() in SUPPORTED
            and state.get(str(f.resolve())) is not None
        )
        counts[category] = tracked
    return counts
