"""Run retrieval first; answer generation is opt-in and cached."""
import argparse
import csv
import hashlib
import json
from statistics import mean
from time import perf_counter

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from .chat import chat_model, local_model
from .data import CACHE, DATA, DOCS, GENERATION, RETRIEVAL, read_jsonl
from .retrieval import K, graph_workflow, vector_retriever

QUESTIONS = read_jsonl(DATA / "benchmark.jsonl")
PROMPT = """Answer concisely using only the supplied Northstar sources. Cite source IDs
in square brackets for claims. If evidence is insufficient, say what is unknown.
Distinguish adopted decisions from proposals and participation from approval."""


def answer_chain(*, lmstudio=False):
    client = local_model() if lmstudio else chat_model()
    identity = ("lmstudio" if lmstudio else "openrouter", client.model_name)
    prompt = ChatPromptTemplate.from_messages([
        ("system", PROMPT), ("human", "Sources:\n{context}\n\nQuestion: {question}")])
    chain = prompt | client | StrOutputParser()

    def answer(question, hits):
        if not hits:
            return "No evidence retrieved."
        context = "\n\n".join(f"[{h['id']}]\n{DOCS[h['id']]}" for h in hits)
        inputs = dict(question=question, context=context)
        # Keep existing OpenRouter cache keys; local runs have a distinct namespace.
        cache_id = identity if lmstudio else identity[1]
        digest = hashlib.sha256(json.dumps([cache_id, PROMPT, inputs]).encode()).hexdigest()
        path = CACHE / f"answer-{digest}.txt"
        if not path.exists():
            text = chain.invoke(inputs).strip()
            if not text:
                raise ValueError("Model returned an empty answer; nothing cached.")
            path.write_text(text, encoding="utf8")
        return path.read_text(encoding="utf8")

    answer.identity = identity
    return answer


def metrics(row, hits):
    relevant = set(row["relevant"])
    retrieved = [h["id"] for h in hits[:K]]
    matched = set(retrieved) & relevant
    return {"precision_at_5": len(matched) / K, "recall_at_5": len(matched) / len(relevant),
            "reciprocal_rank": next((1/i for i, s in enumerate(retrieved, 1)
                                     if s in relevant), 0)}


def evaluate(retrievers, generate=None):
    records = []
    for row in QUESTIONS:
        for name, retrieve in retrievers.items():
            start = perf_counter()
            hits = retrieve(row["question"])
            elapsed = (perf_counter() - start) * 1000
            records.append({**row, "method": name, **metrics(row, hits),
                            "retrieval_ms": round(elapsed, 2), "hits": hits,
                            "answer": generate(row["question"], hits) if generate else ""})
    return records


def save(records, directory, stem):
    (directory / f"{stem}.json").write_text(json.dumps(records, indent=2))
    flat = [{**r, "hits": "; ".join(h["id"] for h in r["hits"]),
             "relevant": "; ".join(r["relevant"]), "manual_correctness": "",
             "review_notes": ""} for r in records]
    with (directory / f"{stem}.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    for method in sorted({r["method"] for r in records}):
        rows = [r for r in records if r["method"] == method]
        print(method, {key: round(mean(r[key] for r in rows), 3) for key in
                       ("precision_at_5", "recall_at_5", "reciprocal_rank", "retrieval_ms")})


def run(graph_only=False, answers=False, *, lmstudio=False):
    answers = answers or lmstudio
    if graph_only and answers:
        raise ValueError("Graph-only benchmark is offline. Omit --answers.")
    flow = graph_workflow()
    methods = {"graph": lambda q: flow.invoke({"question": q})["hits"]}
    if not graph_only:
        methods["vector"] = vector_retriever()
    generate = answer_chain(lmstudio=lmstudio) if answers else None
    records = evaluate(methods, generate)
    if generate:
        for row in records:
            row["provider"], row["model"] = generate.identity
        save(records, GENERATION, generate.identity[0])
    else:
        save(records, RETRIEVAL, "graph_only" if graph_only else "comparison")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph-only", action="store_true")
    parser.add_argument("--answers", action="store_true")
    parser.add_argument("--lmstudio", action="store_true", help="Generate paired answers locally, saving results/generation/lmstudio.*")
    args = parser.parse_args()
    run(args.graph_only, args.answers, lmstudio=args.lmstudio)
