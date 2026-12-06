from __future__ import annotations

from .governance_schema import AgentCapabilityRecord, AgentCapabilityStatus, AgentName


AVAILABLE_STATUSES = {AgentCapabilityStatus.CONFIRMED, AgentCapabilityStatus.PROBABLE}


class AgentCapabilityRegistry:
    def __init__(self) -> None:
        self._records: dict[str, AgentCapabilityRecord] = {}
        for record in self._default_records():
            self.register(record)

    def register(self, record: AgentCapabilityRecord) -> None:
        self._records[record.agent.value] = record

    def get(self, agent: str | AgentName) -> AgentCapabilityRecord:
        key = agent.value if isinstance(agent, AgentName) else str(agent)
        return self._records[key]

    def has_capabilities(self, agent: str | AgentName, required_capabilities: list[str]) -> bool:
        record = self.get(agent)
        return set(required_capabilities).issubset(record.capabilities)

    def is_available(self, agent: str | AgentName) -> bool:
        record = self.get(agent)
        return record.availability in AVAILABLE_STATUSES

    def list_capable_agents(self, required_capabilities: list[str]) -> list[str]:
        capable = []
        for name, record in self._records.items():
            if record.availability in AVAILABLE_STATUSES and set(required_capabilities).issubset(record.capabilities):
                capable.append(name)
        return capable

    def _default_records(self) -> list[AgentCapabilityRecord]:
        return [
            AgentCapabilityRecord(
                agent=AgentName.USER,
                capabilities={"approve", "review"},
                availability=AgentCapabilityStatus.CONFIRMED,
                quota_required=False,
                session_required=False,
                shell_access=False,
                file_read=False,
                file_write=False,
                test_execution=False,
                network_access=False,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=True,
            ),
            AgentCapabilityRecord(
                agent=AgentName.ATLAS,
                capabilities={"read", "write", "test", "evidence", "governance"},
                availability=AgentCapabilityStatus.CONFIRMED,
                quota_required=False,
                session_required=False,
                shell_access=True,
                file_read=True,
                file_write=True,
                test_execution=True,
                network_access=False,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=True,
            ),
            AgentCapabilityRecord(
                agent=AgentName.BIGC,
                capabilities={"read", "write", "test", "evidence"},
                availability=AgentCapabilityStatus.DESIGNED_ONLY,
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
            ),
            AgentCapabilityRecord(
                agent=AgentName.SMALLC,
                capabilities={"read", "write", "test", "evidence"},
                availability=AgentCapabilityStatus.DESIGNED_ONLY,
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
            ),
            AgentCapabilityRecord(
                agent=AgentName.SMALLA,
                capabilities={"read"},
                availability=AgentCapabilityStatus.UNKNOWN,
                quota_required=True,
                session_required=True,
                shell_access=False,
                file_read=True,
                file_write=False,
                test_execution=False,
                network_access=False,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=False,
            ),
            AgentCapabilityRecord(
                agent=AgentName.LOCAL_DETERMINISTIC_TOOLS,
                capabilities={"read", "test", "evidence"},
                availability=AgentCapabilityStatus.CONFIRMED,
                quota_required=False,
                session_required=False,
                shell_access=True,
                file_read=True,
                file_write=False,
                test_execution=True,
                network_access=False,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=True,
            ),
            AgentCapabilityRecord(
                agent=AgentName.FUTURE_REVIEW_AGENT,
                capabilities={"review", "evidence"},
                availability=AgentCapabilityStatus.DESIGNED_ONLY,
                quota_required=True,
                session_required=True,
                shell_access=False,
                file_read=True,
                file_write=False,
                test_execution=False,
                network_access=False,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=True,
            ),
            AgentCapabilityRecord(
                agent=AgentName.FUTURE_SECURITY_REVIEW_AGENT,
                capabilities={"review", "security"},
                availability=AgentCapabilityStatus.DESIGNED_ONLY,
                quota_required=True,
                session_required=True,
                shell_access=False,
                file_read=True,
                file_write=False,
                test_execution=False,
                network_access=False,
                secret_access=False,
                runtime_mutation=False,
                telegram_side_effect=False,
                evidence_capability=True,
            ),
        ]
