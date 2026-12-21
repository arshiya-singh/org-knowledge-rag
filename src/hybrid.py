"""Offline retrieval experiment. Fuse all graph candidates before the top-five cut."""
import csv
import json
from statistics import mean

from .benchmark import QUESTIONS, metrics
from .data import DOCS, EXPERIMENTS
from .retrieval import K, graph_workflow, vector_retriever

RRF_OFFSET = 60
METHODS = ('graph', 'vector', 'restricted_vector', 'minmax', 'rrf')


def ranked(scores):
    # Match the graph baseline's deterministic tie break, including for RRF.
    return sorted(scores, key=lambda doc: (-scores[doc], doc))


def normalize(scores):
    low, high = min(scores.values()), max(scores.values())
    # A flat signal supplies no preference between documents.
    return {doc: (s - low) / (high - low) if high > low else 0.0
            for doc, s in scores.items()}


def fuse(graph_hits, vector_hits):
    """Return full rankings and the contributions of each signal for inspection."""
    graph = {h['id']: h['score'] for h in graph_hits}
    cosine = {h['id']: 1 - h['distance_squared'] / 2 for h in vector_hits}
    restricted = {doc: cosine[doc] for doc in graph}
    scores = {'graph': graph, 'vector': cosine, 'restricted_vector': restricted,
              'minmax': {}, 'rrf': {}}
    details = {}
    if graph:
        g, v = normalize(graph), normalize(restricted)
        gr = {doc: i for i, doc in enumerate(ranked(graph), 1)}
        vr = {doc: i for i, doc in enumerate(ranked(restricted), 1)}
        for doc in graph:
            scores['minmax'][doc] = (g[doc] + v[doc]) / 2
            scores['rrf'][doc] = 1 / (RRF_OFFSET + gr[doc]) + 1 / (RRF_OFFSET + vr[doc])
            details[doc] = dict(graph_rank=gr[doc], semantic_rank=vr[doc],
                                graph_scaled=g[doc], semantic_scaled=v[doc])
    return {method: [{'id': doc, 'score': values[doc]} for doc in ranked(values)]
            for method, values in scores.items()}, details


def run():
    # Exact FAISS over this small corpus lets us reuse the same distances for
    # unrestricted and restricted rankings. Never intersect two top-five lists.
    flow = graph_workflow(top_k=len(DOCS))
    vector = vector_retriever(top_k=len(DOCS))
    rows, traces = [], []
    for q in QUESTIONS:
        state = flow.invoke({'question': q['question']})
        rankings, details = fuse(state['hits'], vector(q['question']))
        traces.append(dict(id=q['id'], question=q['question'], seeds=state['seeds'],
                           rankings=rankings, contributions=details))
        for method in METHODS:
            hits = rankings[method][:K]
            rows.append(dict(id=q['id'], method=method, **metrics(q, hits),
                             hits='; '.join(h['id'] for h in hits)))
    (EXPERIMENTS / 'hybrid.json').write_text(json.dumps(traces, indent=2), encoding='utf8')
    with (EXPERIMENTS / 'hybrid.csv').open('w', newline='', encoding='utf8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print('Method              P@5     R@5     MRR')
    for method in METHODS:
        group = [r for r in rows if r['method'] == method]
        print(f'{method:18}', '   '.join(f'{mean(r[key] for r in group):.3f}'
              for key in ('precision_at_5', 'recall_at_5', 'reciprocal_rank')))
    return rows


if __name__ == '__main__':
    run()
