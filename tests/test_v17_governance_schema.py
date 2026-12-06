from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.governance_schema import (  # noqa: E402
    AgentName,
    ApprovalStatus,
    AuthorityDecision,
    ExecutionStatus,
    RiskLevel,
    enum_values,
)


class GovernanceSchemaTests(unittest.TestCase):
    def test_gs_01_enum_values_valid(self):
        self.assertEqual(enum_values(RiskLevel), ["LOW", "MEDIUM", "HIGH", "CRITICAL"])
        self.assertEqual(str(ExecutionStatus.HUMAN_APPROVAL_REQUIRED), "HUMAN_APPROVAL_REQUIRED")
        self.assertEqual(AgentName.ATLAS.value, "ATLAS")

    def test_gs_02_invalid_value_rejected(self):
        with self.assertRaises(ValueError):
            RiskLevel("INVALID")
        with self.assertRaises(ValueError):
            ApprovalStatus("NOPE")

    def test_gs_03_serialization_stable(self):
        decision = AuthorityDecision(
            allowed=False,
            reason="HUMAN_APPROVAL_REQUIRED",
            required_approval=True,
            risk_level=RiskLevel.HIGH,
            violations=["REQUIRES_APPROVAL"],
        )
        self.assertEqual(
            decision.to_dict(),
            {
                "allowed": False,
                "reason": "HUMAN_APPROVAL_REQUIRED",
                "required_approval": True,
                "risk_level": "HIGH",
                "violations": ["REQUIRES_APPROVAL"],
            },
        )


if __name__ == "__main__":
    unittest.main()
