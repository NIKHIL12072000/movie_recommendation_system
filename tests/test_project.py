import unittest
import numpy as np
from app.main import local_intent, search, validate_intent
from app.embeddings import embed
from app.lab import bpe_demo, gpt_demo
from app.languages import detect_languages
from app.live_catalog import build_query

class ProjectTests(unittest.TestCase):
    def test_language_preferences(self):
        self.assertEqual(detect_languages("Hindi"), (["hin"], []))
        self.assertEqual(detect_languages("Recent Japanese action movies without English"),
                         (["jpn"], ["eng"]))
        intent = local_intent("Hindi action movies")
        self.assertEqual(intent["languages"], ["hin"])
        self.assertIn('"hin"', build_query(intent))

    def test_intent_and_filters(self):
        intent = local_intent("Recent action TV shows without horror")
        self.assertEqual(intent["type"], "TV series")
        self.assertIn("Action", intent["genres"])
        self.assertIn("Horror", intent["exclude_genres"])
        candidates = [
            {"id": "Q1", "title": "Example series", "year": 2025, "type": "TV series",
             "genres": ["Action"], "description": "A fictional action series."},
            {"id": "Q2", "title": "Example horror series", "year": 2025, "type": "TV series",
             "genres": ["Action", "Horror"], "description": "A fictional horror series."},
        ]
        data = search("Recent action TV shows without horror", intent, "Test", candidates)
        self.assertTrue(all(x["type"] == "TV series" for x in data["results"]))
        self.assertTrue(all("Horror" not in x["genres"] for x in data["results"]))

    def test_invalid_model_output(self):
        fallback = local_intent("A comedy movie")
        self.assertEqual(validate_intent({"type": "invalid"}, fallback), fallback)

    def test_embeddings(self):
        vectors = embed(["action thriller", "funny comedy"])
        self.assertEqual(vectors.shape, (2, 384))
        np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4)

    def test_bpe(self):
        demo = bpe_demo("a light action movie")
        self.assertGreater(len(demo["steps"]), 0)
        self.assertEqual(len(demo["stages"]), len(demo["steps"]) + 1)
        self.assertLess(len(demo["tokens"]), demo["bytes"])

    def test_causal_attention(self):
        demo = gpt_demo("a light action movie")
        attention = np.array(demo["attention"])
        self.assertTrue(np.all(np.triu(attention, 1) == 0))
        np.testing.assert_allclose(attention.sum(axis=1), 1, atol=.003)
        self.assertGreater(demo["predictions"][0]["probability"], 0)

if __name__ == "__main__":
    unittest.main()
