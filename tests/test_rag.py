import csv
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from langchain_core.embeddings import DeterministicFakeEmbedding

from scripts.export_corpus import documents
from src import chat, graph
from src.extract import Edge, Proposals, normalize
from src.benchmark import QUESTIONS, evaluate, metrics
from src.data import DOCS
from src.retrieval import graph_workflow, vector_retriever


class TestRag(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(DOCS, {d["id"]: d["text"] for d in documents()})
        self.assertEqual(len(QUESTIONS), 10)
        for row in QUESTIONS:
            self.assertTrue(row["relevant"])
            self.assertTrue(set(row["relevant"]) <= DOCS.keys())

    def test_review_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.csv"
            with patch.object(graph, "REVIEW", path):
                for approved in ["", "yes"]:
                    with path.open("w", newline="") as f:
                        out = csv.writer(f)
                        out.writerow(["approved","source","digest","subject","predicate","object","quote"])
                        out.writerow([approved,"wiki/compute",graph.candidate_source_hash("wiki/compute"),
                                      "Forge","DEPENDS_ON","report-builds","report-builds"])
                    self.assertEqual(graph.build_graph().has_edge("Forge", "report-builds"),
                                     approved == "yes")

    def test_graph(self):
        g = graph.build_graph()
        self.assertGreaterEqual(len(g), 20)
        self.assertTrue(all(d["source"] in DOCS for _, _, d in g.edges(data=True)))
        flow = graph_workflow(g, generate=lambda q, hits: len(hits))
        result = flow.invoke({"question": "Object storage"})
        self.assertIn("org/ownership", [h["id"] for h in result["hits"]])
        self.assertEqual(result["answer"], len(result["hits"]))
        self.assertEqual(flow.invoke({"question": "zzyyxx"})["hits"], [])

    def test_paired_smoke(self):
        # Fake vectors exercise integration only, never used for reported scores.
        vector = vector_retriever(DeterministicFakeEmbedding(size=64))
        flow = graph_workflow()
        self.assertEqual(vector(DOCS["wiki/compute"])[0]["id"], "wiki/compute")
        rows = evaluate({"vector": vector, "graph": lambda q: flow.invoke({"question":q})["hits"]})
        self.assertEqual(len(rows), 20)
        for row in rows:
            ids = [h["id"] for h in row["hits"]]
            self.assertLessEqual(len(ids), 5)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(set(ids) <= DOCS.keys())

    def test_proposal_is_not_the_metric(self):
        g = graph.build_graph()
        self.assertEqual(g.nodes["Export completion tracking"]["kind"], "Proposal")
        self.assertFalse(g.has_edge("Eli", "Export completion"))
        for left, relation, right in [
            ("Eli", "PROPOSED", "Export completion tracking"),
            ("Export completion tracking", "TRACKS", "Export completion"),
            ("Export completion tracking", "SEPARATES_FROM", "API availability"),
        ]:
            self.assertTrue(g.has_edge(left, right, ("meeting/upload_retries", relation)))

    def test_announcement_and_proposal_have_separate_sources(self):
        graph_data = graph.build_graph()
        claims = graph_data["Mira"]["Four-attempt limit"]
        self.assertIn(("meeting/upload_retries", "ANNOUNCED"), claims)
        self.assertIn(("postmortem/uploads", "PROPOSED"), claims)
        self.assertIn("We'll randomize", claims["meeting/upload_retries", "ANNOUNCED"]["quote"])
        self.assertNotIn(("meeting/upload_retries", "PROPOSED"), claims)

    def test_constraint_is_not_a_metric(self):
        g = graph.build_graph()
        self.assertEqual(g.nodes["Write latency"]["kind"], "Metric")
        self.assertEqual(g.nodes["Write bottleneck"]["kind"], "Constraint")
        self.assertIn(("meeting/upload_retries", "IDENTIFIED"), g["Uma"]["Write bottleneck"])

    def test_candidate_validation(self):
        source = "meeting/upload_retries"
        g = graph.build_graph()
        observation = Edge(subject="object store", predicate="RETURNED", object="503s",
                           quote="the object store began returning 503s.")
        metric = Edge(subject="eli", predicate="PROPOSED", object="export completion",
                      quote="Let's track how quickly accepted exports finish")
        candidates = [metric, observation.model_copy(update={"quote": "not in this source"}),
                      observation, observation]
        self.assertEqual(list(normalize(candidates, source, g)),
                         [observation.model_copy(update={"subject": "Object storage"})])
        self.assertEqual(list(normalize([], source, g)), [])
        announcement = Edge(subject="Mira (Compute)", predicate="ANNOUNCED",
                            object="Four-attempt limit", quote="We'll randomize the wait")
        self.assertEqual(next(normalize([announcement], source, g)).subject, "Mira")
        unknown = announcement.model_copy(update={"subject": "Mira (Finance)"})
        self.assertEqual(next(normalize([unknown], source, g)).subject, "Mira (Finance)")

    def test_free_model_guard(self):
        with patch.dict(os.environ, OPENROUTER_API_KEY=""):
            with self.assertRaisesRegex(ValueError, "OPENROUTER_API_KEY"):
                chat.chat_model()
        with patch.dict(os.environ, OPENROUTER_API_KEY="test"), patch.object(chat, "MODEL", "paid"):
            with self.assertRaisesRegex(ValueError, ":free"):
                chat.chat_model()

    def test_local_generation_uses_loopback(self):
        with patch.dict(os.environ, OPENROUTER_API_KEY="", LM_STUDIO_MODEL="test-local"):
            client = chat.local_model()
            self.assertEqual(client.model_name, "test-local")
            self.assertEqual(str(client.root_client.base_url), "http://127.0.0.1:1234/v1/")

    def test_structured_openrouter_request(self):
        def respond(request):
            self.assertEqual(str(request.url), "https://openrouter.ai/api/v1/chat/completions")
            self.assertEqual(request.headers["authorization"], "Bearer fake-key")
            payload = json.loads(request.content)
            self.assertTrue(payload["model"].endswith(":free"))
            self.assertTrue(payload["response_format"]["json_schema"]["strict"])
            self.assertTrue(payload["provider"]["require_parameters"])
            return httpx.Response(200, json={
                "id": "test", "created": 1, "model": payload["model"],
                "object": "chat.completion", "choices": [{"index": 0, "finish_reason": "stop",
                "message": {"role": "assistant", "content": '{"edges": []}'}}]})

        with patch.dict(os.environ, OPENROUTER_API_KEY="fake-key"), patch.object(chat, "_LIMIT", None):
            llm = chat.chat_model()
            with httpx.Client(transport=httpx.MockTransport(respond)) as client:
                llm.root_client._client = client
                structured = llm.with_structured_output(Proposals, method="json_schema", strict=True)
                self.assertEqual(structured.invoke("Example").edges, [])

    def test_depth_expands_candidates_before_ranking(self):
        import networkx as nx

        g = nx.MultiDiGraph()
        for i in range(6):
            g.add_edge(f"node{i}", f"node{i+1}", relation="LINKS", source=f"doc{i}")
        state = {"question": "node0"}
        shallow = graph_workflow(g).invoke(state)
        deep = graph_workflow(g, depth_limit=5).invoke(state)
        self.assertEqual(shallow["candidate_ids"], ["doc0", "doc1"])
        self.assertEqual(deep["candidate_ids"], [f"doc{i}" for i in range(5)])
        with self.assertRaises(ValueError):
            graph_workflow(g, depth_limit=0)

    def test_scores(self):
        row = {"relevant": ["a", "c"]}
        self.assertEqual(metrics(row, [{"id":"b"}, {"id":"a"}]),
                         dict(precision_at_5=.2, recall_at_5=.5, reciprocal_rank=.5))
