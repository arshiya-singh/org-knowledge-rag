import unittest

from src.hybrid import fuse
from src.retrieval import graph_workflow, K
from src.data import DOCS


class TestFusion(unittest.TestCase):
    def test_candidate_filter_and_scoring(self):
        graph = [dict(id='a', score=10), dict(id='b', score=6), dict(id='c', score=2)]
        vector = [dict(id='outside', distance_squared=0), dict(id='b', distance_squared=0.2),
                  dict(id='a', distance_squared=0.6), dict(id='c', distance_squared=1)]
        scores, parts = fuse(graph, vector)
        self.assertEqual(scores['vector'][0]['id'], 'outside')
        self.assertEqual(parts['b']['semantic_rank'], 1)
        for key in ('rrf', 'minmax', 'restricted_vector'):
            self.assertEqual({h['id'] for h in scores[key]}, {'a', 'b', 'c'})
        self.assertAlmostEqual(parts['a']['semantic_scaled'], 0.5)
        self.assertAlmostEqual(scores['minmax'][0]['score'], 0.75)
        self.assertAlmostEqual(scores['rrf'][0]['score'], 1/61 + 1/62)

    def test_empty_and_constant_signals(self):
        v = [dict(id='a', distance_squared=0.2)]
        self.assertEqual(fuse([], v)[0]['rrf'], [])
        scores, _ = fuse([dict(id='a', score=4)], v)
        self.assertEqual(scores['minmax'][0]['score'], 0)
        self.assertEqual(scores['rrf'][0]['score'], 2/61)

    def test_full_graph_candidates_preserve_baseline(self):
        state = {'question': 'Which services depend on object storage?'}
        baseline = graph_workflow().invoke(state)
        full = graph_workflow(top_k=len(DOCS)).invoke(state)
        self.assertGreater(len(full['hits']), K)
        self.assertEqual(full['hits'][:K], baseline['hits'])
        self.assertEqual({h['id'] for h in full['hits']}, set(full['candidate_ids']))
