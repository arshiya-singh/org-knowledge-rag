"""Shared inputs. Never index reference answers or the evaluation directory."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RETRIEVAL = RESULTS / "retrieval"
GENERATION = RESULTS / "generation"
EXPERIMENTS = RESULTS / "experiments"
for directory in (RETRIEVAL, GENERATION, EXPERIMENTS):
    directory.mkdir(parents=True, exist_ok=True)
CACHE = ROOT / ".cache"
CACHE.mkdir(exist_ok=True)
MODEL = os.getenv("OPENROUTER_MODEL", "prime-intellect/intellect-4:free").strip()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines() if line]


DOCS = {d["id"]: d["text"] for d in read_jsonl(DATA / "documents.jsonl")}
