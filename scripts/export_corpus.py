"""Export one JSONL record per source document (Python 3.9+)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CORPUS = DATA / "corpus"


def documents():
    for path in sorted(CORPUS.glob("*/*")):
        if path.suffix not in {".md", ".py"}:
            continue
        text = path.read_text(encoding="utf-8").strip()
        yield {
            "id": path.relative_to(CORPUS).with_suffix("").as_posix(),
            "topic": path.stem,
            "source_type": path.parent.name,
            "path": path.relative_to(ROOT).as_posix(),
            "title": text.splitlines()[0].removeprefix("# ").strip('"'),
            "text": text,
        }


if __name__ == "__main__":
    output = DATA / "documents.jsonl"
    with output.open("w", encoding="utf-8") as stream:
        for doc in documents():
            print(json.dumps(doc, ensure_ascii=False), file=stream)
