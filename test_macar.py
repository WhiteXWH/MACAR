import json
import runpy
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from util.dataProcess import Tool


class EvaluationTests(unittest.TestCase):
    def test_order_and_cutoffs(self):
        for labels in (["A.a", "B.b"], ["B.b", "A.a"]):
            scores = Tool().evaluate_(labels, ["6. B.b", "1. A.a"])
            np.testing.assert_allclose(scores, [[1, 1, 1], [1, 1, 1], [.5, .5, 2/3]])

    def test_constructor_scope(self):
        for label, prediction in [("X.init", "Y.initialize"), ("A.<init>", "B.<init>"),
                                  ("A.isInfinite", "B.setAffinity")]:
            self.assertFalse(np.any(Tool().evaluate_([label], ["1. " + prediction])))
        labels = ["p.FooBar.FooBar()", "p.FooBar.__init__"]
        scores = Tool().evaluate_(labels, ["1.p.FooBar.<init>()", "2. p.FooBar.FooBar"])
        np.testing.assert_allclose(scores, np.ones((3, 3)))

    def test_rank_boundaries(self):
        answers = ["0. A.a", "11. A.a", "100. A.a", "10.A.a"]
        scores = Tool().evaluate_(["A.a"], answers)
        np.testing.assert_allclose(scores, [[0, 0, 1], [0, 0, .1], [0, 0, .1]])

    def test_duplicate_ranks_and_overloads(self):
        scores = Tool().evaluate_(["A.a(int)", "A.a()", "B.b"], ["1. A.a", "1. B.b", "2. A.a"])
        np.testing.assert_allclose(scores[2], [.5] * 3)

    def test_cached_answer(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "input.json"
            source.write_text(json.dumps({"1": {"Query": "q", "GroundTruth": ["A.a"],
                                                 "Answer": ["1.A.a", "2.B.b"]}}))
            args = ["MACAR.py", "--model", "gpt-4", "--dataset", str(source),
                    "--output_dir", directory, "--agent1_answer_dir", str(source)]
            replies = ["```java\nA.a();\n```\nExplanation", "1.A.a", "1.A.a"]
            with patch.object(sys, "argv", args), patch.object(Tool, "get_answer_from_gpt",
                                                              side_effect=replies) as generate:
                runpy.run_module("MACAR", run_name="__main__")
            result = Tool.read_json(Path(directory) / "MACAR(GPT-4)-New-Benchmark.json")["1"]
            self.assertEqual(result["RecommendationList1"], ["1.A.a", "2.B.b"])
            self.assertIn("1.A.a\n2.B.b", generate.call_args.args[1])
            self.assertEqual(result["Code"], ["A.a();"])
