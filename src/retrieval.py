"""Both retrievers return ranked source IDs and inspectable retrieval traces."""
import hashlib
import json
import re
from typing import TypedDict

import networkx as nx
from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings
from langgraph.graph import END, START, StateGraph

from .data import CACHE, DOCS
from .graph import build_graph

K = 5
EMBEDDING = "sentence-transformers/all-MiniLM-L6-v2"


class CachedEmbeddings(Embeddings):
    def __init__(self):
        self.client = None

    def embed_documents(self, texts):
        paths = [CACHE / (hashlib.sha256(f"{EMBEDDING}:512:{t}".encode()).hexdigest() + ".json")
                 for t in texts]
        missing = {p: t for p, t in zip(paths, texts) if not p.exists()}
        if missing:
            if self.client is None:
                from sentence_transformers import SentenceTransformer
                try:
                    self.client = SentenceTransformer(EMBEDDING, device="cpu", local_files_only=True)
                except OSError:
                    self.client = SentenceTransformer(EMBEDDING, device="cpu")
                # MiniLM defaults to 256 wordpieces; its encoder supports 512.
                self.client.max_seq_length = 512
            vectors = self.client.encode(list(missing.values()), show_progress_bar=False).tolist()
            for path, vector in zip(missing, vectors, strict=True):
                path.write_text(json.dumps(vector))
        return [json.loads(path.read_text()) for path in paths]

    def embed_query(self, text):
        return self.embed_documents([text])[0]


def vector_retriever(embeddings=None, *, top_k=K):
    # Each short corpus item is one retrieval unit in BOTH systems.
    index = FAISS.from_texts(list(DOCS.values()), embeddings or CachedEmbeddings(),
                             metadatas=[{"id": s} for s in DOCS], normalize_L2=True)

    def retrieve(question):
        hits = index.similarity_search_with_score(question, k=top_k)
        return [{"id": doc.metadata["id"], "distance_squared": float(distance)}
                for doc, distance in hits]

    return retrieve


STOP = set("the and what who did how were was this does that from for its with are why "
           "which their they when our has have about".split())


def terms(text):
    return {w.removesuffix("s") for w in re.findall(r"[a-z0-9]+", text.lower())
            if w not in STOP and (len(w) >= 3 or w.isdigit())}


class Search(TypedDict, total=False):
    question: str
    seeds: list[str]
    hits: list[dict]
    candidate_ids: list[str]
    answer: str


def graph_workflow(graph=None, generate=None, *, seed_limit=6, depth_limit=2, top_k=K):
    """Control starting entities and traversal depth independently of the top-K cutoff."""
    if depth_limit < 1:
        raise ValueError("depth_limit must be positive")
    if seed_limit < 1:
        raise ValueError("seed_limit must be positive")
    graph = build_graph() if graph is None else graph
    view = graph.to_undirected(as_view=True)
    labels = {n: terms(n) for n in graph}

    def link(state):
        words = terms(state["question"])
        # Prefer complete labels and longer matches; never inspect reference answers.
        scores = {n: len(words & tokens) / len(tokens) ** 0.5
                  for n, tokens in labels.items() if words & tokens}
        return {"seeds": sorted(scores, key=scores.get, reverse=True)[:seed_limit]}

    def traverse(state):
        words = terms(state["question"])
        evidence = {}
        for seed in state["seeds"]:
            paths = {seed: [seed]}
            # Stable tie-breaking when multiple shortest paths share a destination.
            for previous, node in nx.bfs_edges(view, seed, depth_limit=depth_limit, sort_neighbors=sorted):
                path = paths[previous] + [node]
                paths[node] = path
                for a, b in [(previous, node), (node, previous)]:
                    for edge in graph.get_edge_data(a, b, default={}).values():
                        relation = edge["relation"]
                        covered = words & (labels[a] | labels[b] | terms(relation))
                        score = (1 + len(covered)) / (len(path) - 1)
                        source = edge["source"]
                        trace = f"{a} --{relation}--> {b}"
                        matches = evidence.setdefault(source, {})
                        if trace not in matches or score > matches[trace]["score"]:
                            matches[trace] = {"edge": trace, "path": path, "score": score}
        hits = []
        for source, matches in evidence.items():
            best = sorted(matches.values(), key=lambda t: -t["score"])[:3]
            hits.append({"id": source, "score": sum(t["score"] for t in best), "trace": best})
        return {"candidate_ids": sorted(evidence),
                "hits": sorted(hits, key=lambda h: (-h["score"], h["id"]))[:top_k]}

    flow = StateGraph(Search)
    flow.add_node("link", link)
    flow.add_node("traverse", traverse)
    flow.add_edge(START, "link")
    flow.add_edge("link", "traverse")
    if generate:
        def respond(state):
            return {"answer": generate(state["question"], state["hits"])}
        flow.add_node("answer", respond)
        flow.add_edge("traverse", "answer")
        flow.add_edge("answer", END)
    else:
        flow.add_edge("traverse", END)
    return flow.compile()
