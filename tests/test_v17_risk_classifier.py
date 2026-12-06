from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.governance_schema import RiskLevel  # noqa: E402
from core.governance.risk_classifier import RiskClassifier  # noqa: E402


class RiskClassifierTests(unittest.TestCase):
    def setUp(self):
        self.classifier = RiskClassifier()

    def test_rk_01_read_only_is_low(self):
        self.assertEqual(self.classifier.classify("read_only"), RiskLevel.LOW)

    def test_rk_02_isolated_poc_is_medium(self):
        self.assertEqual(self.classifier.classify("isolated_poc"), RiskLevel.MEDIUM)

    def test_rk_03_code_modify_is_high(self):
        self.assertEqual(self.classifier.classify("code_modification"), RiskLevel.HIGH)

    def test_rk_04_runtime_telegram_secret_is_critical(self):
        self.assertEqual(
            self.classifier.classify(["read_only", "telegram_side_effect", "secret_access"]),
            RiskLevel.CRITICAL,
        )


if __name__ == "__main__":
    unittest.main()
