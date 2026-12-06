from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.agent_capability_registry import AgentCapabilityRegistry  # noqa: E402
from core.governance.delegation_policy import DelegationPolicy  # noqa: E402
from core.governance.governance_schema import (  # noqa: E402
    AgentCapabilityRecord,
    AgentCapabilityStatus,
    AgentName,
    DelegationRequest,
    RiskLevel,
)


def _active_record(agent: AgentName) -> AgentCapabilityRecord:
    return AgentCapabilityRecord(
        agent=agent,
        capabilities={"read", "write", "test", "evidence"},
        availability=AgentCapabilityStatus.CONFIRMED,
        quota_required=True,
        session_required=True,
        shell_access=True,
        file_read=True,
        file_write=True,
        test_execution=True,
        network_access=False,
        secret_access=False,
        runtime_mutation=False,
        telegram_side_effect=False,
        evidence_capability=True,
    )


class DelegationPolicyTests(unittest.TestCase):
    def setUp(self):
        self.registry = AgentCapabilityRegistry()
        self.registry.register(_active_record(AgentName.BIGC))
        self.registry.register(_active_record(AgentName.SMALLC))
        self.policy = DelegationPolicy(self.registry)

    def test_dg_01_primary_available(self):
        decision = self.policy.evaluate(
            DelegationRequest(
                task_type="CODE_REVIEW",
                risk_level=RiskLevel.LOW,
                required_capabilities=["read", "test"],
            )
        )
        self.assertEqual(decision.primary_agent, "BIGC")
        self.assertEqual(decision.reason, "PRIMARY_AVAILABLE")

    def test_dg_02_primary_unavailable_fallback(self):
        decision = self.policy.evaluate(
            DelegationRequest(
                task_type="CODE_REVIEW",
                risk_level=RiskLevel.LOW,
                required_capabilities=["read", "test"],
                agent_availability={"BIGC": False},
            )
        )
        self.assertEqual(decision.primary_agent, "SMALLC")
        self.assertEqual(decision.reason, "PRIMARY_UNAVAILABLE_FALLBACK")

    def test_dg_03_quota_exhausted(self):
        decision = self.policy.evaluate(
            DelegationRequest(
                task_type="CODE_REVIEW",
                risk_level=RiskLevel.LOW,
                required_capabilities=["read", "test"],
                quota_state={"BIGC": "EXHAUSTED"},
            )
        )
        self.assertEqual(decision.primary_agent, "SMALLC")

    def test_dg_04_session_unavailable(self):
        decision = self.policy.evaluate(
            DelegationRequest(
                task_type="CODE_REVIEW",
                risk_level=RiskLevel.LOW,
                required_capabilities=["read", "test"],
                session_state={"BIGC": "UNAVAILABLE"},
            )
        )
        self.assertEqual(decision.primary_agent, "SMALLC")

    def test_dg_05_high_risk_human_escalation(self):
        decision = self.policy.evaluate(
            DelegationRequest(
                task_type="CODE_REVIEW",
                risk_level=RiskLevel.HIGH,
                required_capabilities=["read", "test"],
            )
        )
        self.assertTrue(decision.human_escalation_required)
        self.assertIsNone(decision.primary_agent)

    def test_dg_06_no_circular_delegation(self):
        decision = self.policy.evaluate(
            DelegationRequest(
                task_type="LOCAL_DIAGNOSTIC",
                risk_level=RiskLevel.LOW,
                required_capabilities=["read", "test"],
            )
        )
        self.assertNotEqual(decision.primary_agent, decision.review_agent)
        self.assertNotEqual(decision.secondary_agent, decision.review_agent)


if __name__ == "__main__":
    unittest.main()
