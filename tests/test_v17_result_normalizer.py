from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.result_normalizer import ResultNormalizer  # noqa: E402


class ResultNormalizerTests(unittest.TestCase):
    def setUp(self):
        self.normalizer = ResultNormalizer()

    def test_rn_01_bigc_result_normalize(self):
        result = self.normalizer.normalize(
            {
                "task_id": "T20-001",
                "executor": "BIGC",
                "result_status": "success",
                "files_read": ["a.py"],
                "tests_executed": ["unit"],
                "confirmed": ["schema implemented"],
            }
        )
        self.assertEqual(result.result_status.value, "COMPLETED")
        self.assertEqual(result.executor, "BIGC")

    def test_rn_02_smallc_result_normalize(self):
        result = self.normalizer.normalize(
            {
                "task_id": "T20-002",
                "executor": "SMALLC",
                "result_status": "blocked",
                "files_modified": ["report.md"],
                "approval_required": True,
            }
        )
        self.assertEqual(result.result_status.value, "BLOCKED")
        self.assertTrue(result.approval_required)

    def test_rn_03_missing_required_field(self):
        with self.assertRaisesRegex(ValueError, "MISSING_REQUIRED_FIELD"):
            self.normalizer.normalize({"executor": "BIGC", "result_status": "success"})

    def test_rn_04_unsupported_status(self):
        with self.assertRaisesRegex(ValueError, "UNSUPPORTED_STATUS"):
            self.normalizer.normalize({"task_id": "T20-004", "executor": "BIGC", "result_status": "mystery"})

    def test_rn_05_confirmed_probable_unknown_separation(self):
        result = self.normalizer.normalize(
            {
                "task_id": "T20-005",
                "executor": "BIGC",
                "result_status": "completed",
                "confirmed": ["a"],
                "probable": ["b"],
                "unknown": ["c"],
            }
        )
        self.assertEqual(result.confirmed, ["a"])
        self.assertEqual(result.probable, ["b"])
        self.assertEqual(result.unknown, ["c"])


if __name__ == "__main__":
    unittest.main()
