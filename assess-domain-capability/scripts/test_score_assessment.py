#!/usr/bin/env python3
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).with_name("score_assessment.py")


def load_module():
    spec = importlib.util.spec_from_file_location("score_assessment", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ScoreAssessmentTest(unittest.TestCase):
    def test_scores_mixed_assessment_and_flags_self_objective_gap(self):
        module = load_module()
        assessment = {
            "assessment_id": "sample",
            "title": "Sample capability assessment",
            "dimensions": [
                {"id": "knowledge", "name": "Knowledge", "weight": 1},
                {"id": "application", "name": "Application", "weight": 1},
            ],
            "items": [
                {
                    "id": "S01",
                    "type": "self_rating",
                    "dimension_id": "knowledge",
                    "weight": 0.5,
                    "max_score": 10,
                },
                {
                    "id": "K01",
                    "type": "single_choice",
                    "dimension_id": "knowledge",
                    "weight": 2,
                    "correct_answer": "B",
                },
                {
                    "id": "C01",
                    "type": "scenario_choice",
                    "dimension_id": "application",
                    "weight": 2,
                    "scoring": {"A": 0.0, "B": 0.5, "C": 1.0},
                },
                {
                    "id": "Q01",
                    "type": "subjective",
                    "dimension_id": "application",
                    "weight": 1,
                    "max_score": 10,
                },
            ],
        }
        responses = {
            "respondent_id": "local-user",
            "answers": {
                "S01": 9,
                "K01": "B",
                "C01": "B",
                "Q01": {"text": "Short answer", "score": 6},
            },
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            assessment_path = Path(tmpdir) / "assessment.json"
            responses_path = Path(tmpdir) / "responses.json"
            output_path = Path(tmpdir) / "result.json"
            assessment_path.write_text(json.dumps(assessment), encoding="utf-8")
            responses_path.write_text(json.dumps(responses), encoding="utf-8")

            exit_code = module.main(
                [
                    "--assessment",
                    str(assessment_path),
                    "--responses",
                    str(responses_path),
                    "--output",
                    str(output_path),
                ]
            )

            self.assertEqual(exit_code, 0)
            result = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(result["total_score"], 72.0)
            self.assertEqual(result["dimensions"]["knowledge"]["score"], 98.0)
            self.assertEqual(result["dimensions"]["application"]["score"], 53.33)
            self.assertEqual(result["coverage"]["answered_items"], 4)
            self.assertIn("High self-rating exceeds objective evidence", result["flags"][0])


if __name__ == "__main__":
    unittest.main()
