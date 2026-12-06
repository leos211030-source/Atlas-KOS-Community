from __future__ import annotations

from .agent_capability_registry import AgentCapabilityRegistry
from .governance_schema import AgentName, DelegationDecision, DelegationRequest, RiskLevel


LOCAL_TASK_TYPES = {"LOCAL_DIAGNOSTIC", "RUNTIME_DIAGNOSTIC", "ISOLATED_TEST", "TEST"}


class DelegationPolicy:
    def __init__(self, registry: AgentCapabilityRegistry | None = None) -> None:
        self.registry = registry or AgentCapabilityRegistry()

    def evaluate(self, request: DelegationRequest) -> DelegationDecision:
        review_agent = self._pick_review_agent(set())
        if request.risk_level in {RiskLevel.HIGH, RiskLevel.CRITICAL}:
            return DelegationDecision(
                primary_agent=None,
                secondary_agent=None,
                review_agent=review_agent,
                fallback_allowed=False,
                human_escalation_required=True,
                reason="HIGH_RISK_REQUIRES_HUMAN_ESCALATION",
            )

        selected_agents = self._candidate_agents(request.task_type)
        available_agents = self._available_capable_agents(selected_agents, request)
        if not available_agents:
            return DelegationDecision(
                primary_agent=None,
                secondary_agent=None,
                review_agent=review_agent,
                fallback_allowed=False,
                human_escalation_required=True,
                reason="NO_CAPABLE_AGENT_AVAILABLE",
            )

        primary = available_agents[0]
        secondary = available_agents[1] if len(available_agents) > 1 else None
        review_agent = self._pick_review_agent({primary, secondary} if secondary else {primary})
        reason = "PRIMARY_AVAILABLE"
        if primary != selected_agents[0]:
            reason = "PRIMARY_UNAVAILABLE_FALLBACK"

        return DelegationDecision(
            primary_agent=primary,
            secondary_agent=secondary,
            review_agent=review_agent,
            fallback_allowed=secondary is not None,
            human_escalation_required=False,
            reason=reason,
        )

    def _candidate_agents(self, task_type: str) -> list[str]:
        if task_type in LOCAL_TASK_TYPES:
            return [
                AgentName.ATLAS.value,
                AgentName.LOCAL_DETERMINISTIC_TOOLS.value,
                AgentName.SMALLC.value,
                AgentName.BIGC.value,
            ]
        return [
            AgentName.BIGC.value,
            AgentName.SMALLC.value,
            AgentName.ATLAS.value,
            AgentName.LOCAL_DETERMINISTIC_TOOLS.value,
        ]

    def _available_capable_agents(self, candidates: list[str], request: DelegationRequest) -> list[str]:
        resolved: list[str] = []
        for agent in candidates:
            if not self.registry.has_capabilities(agent, request.required_capabilities):
                continue
            if not self._agent_available(agent, request):
                continue
            resolved.append(agent)
        return resolved

    def _agent_available(self, agent: str, request: DelegationRequest) -> bool:
        if agent in request.agent_availability and not request.agent_availability[agent]:
            return False
        if request.quota_state.get(agent, "OK") != "OK":
            return False
        if request.session_state.get(agent, "OK") != "OK":
            return False
        return self.registry.is_available(agent)

    def _pick_review_agent(self, excluded_agents: set[str]) -> str:
        for agent in (AgentName.FUTURE_REVIEW_AGENT.value, AgentName.USER.value):
            if agent not in excluded_agents:
                return agent
        return AgentName.USER.value
