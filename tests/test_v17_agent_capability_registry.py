from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.agent_capability_registry import AgentCapabilityRegistry  # noqa: E402
from core.governance.governance_schema import AgentCapabilityRecord, AgentCapabilityStatus, AgentName  # noqa: E402


class AgentCapabilityRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = AgentCapabilityRegistry()

    def test_registry_contains_expected_defaults(self):
        atlas = self.registry.get(AgentName.ATLAS)
        self.assertEqual(atlas.availability, AgentCapabilityStatus.CONFIRMED)
        self.assertTrue(atlas.file_write)
        self.assertIn("governance", atlas.capabilities)

    def test_registry_allows_override_for_designed_agent(self):
        self.registry.register(
            AgentCapabilityRecord(
                agent=AgentName.BIGC,
                capabilities={"read", "write", "test", "evidence"},
                availability=AgentCapabilityStatus.CONFIRMED,
                quota_required=True,
                session_required=True,
                shell_access=True,
                file_read=True,
                file_write=True,
                test_execution=True,
                network_access=True,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=True,
            )
        )
        capable = self.registry.list_capable_agents(["read", "test"])
        self.assertIn("BIGC", capable)


if __name__ == "__main__":
    unittest.main()
