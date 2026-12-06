from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from datetime import datetime
from enum import Enum
from typing import Any


class StringEnum(str, Enum):
    def __str__(self) -> str:
        return self.value


class RiskLevel(StringEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class PermissionLevel(StringEnum):
    READ_ONLY = "READ_ONLY"
    WRITE_SAFE_NEW = "WRITE_SAFE_NEW"
    WRITE_EXISTING_NON_RUNTIME = "WRITE_EXISTING_NON_RUNTIME"
    RUNTIME_MUTATION = "RUNTIME_MUTATION"
    SECRET_ACCESS = "SECRET_ACCESS"


class ApprovalStatus(StringEnum):
    NOT_REQUIRED = "NOT_REQUIRED"
    REQUIRED = "REQUIRED"
    APPROVED = "APPROVED"
    DENIED = "DENIED"
    EXPIRED = "EXPIRED"


class ExecutionStatus(StringEnum):
    PENDING = "PENDING"
    ALLOWED = "ALLOWED"
    DENIED = "DENIED"
    HUMAN_APPROVAL_REQUIRED = "HUMAN_APPROVAL_REQUIRED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"


class ReviewStatus(StringEnum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    NEEDS_HUMAN_ACTION = "NEEDS_HUMAN_ACTION"
    VERIFIED = "VERIFIED"
    INVALID = "INVALID"


class ResultStatus(StringEnum):
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    PARTIALLY_COMPLETED = "PARTIALLY_COMPLETED"
    HUMAN_DECISION_REQUIRED = "HUMAN_DECISION_REQUIRED"


class EvidenceType(StringEnum):
    COMMAND = "COMMAND"
    TEST = "TEST"
    FILE_HASH = "FILE_HASH"
    REPORT = "REPORT"
    PROCESS_SNAPSHOT = "PROCESS_SNAPSHOT"
    LOCK_METADATA = "LOCK_METADATA"


class AgentCapabilityStatus(StringEnum):
    CONFIRMED = "CONFIRMED"
    PROBABLE = "PROBABLE"
    UNKNOWN = "UNKNOWN"
    DESIGNED_ONLY = "DESIGNED_ONLY"
    DENIED = "DENIED"


class AgentName(StringEnum):
    USER = "USER"
    ATLAS = "ATLAS"
    BIGC = "BIGC"
    SMALLC = "SMALLC"
    SMALLA = "SMALLA"
    LOCAL_DETERMINISTIC_TOOLS = "LOCAL_DETERMINISTIC_TOOLS"
    FUTURE_REVIEW_AGENT = "FUTURE_REVIEW_AGENT"
    FUTURE_SECURITY_REVIEW_AGENT = "FUTURE_SECURITY_REVIEW_AGENT"


def _serialize(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, datetime):
        return value.isoformat()
    if is_dataclass(value):
        return {key: _serialize(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {key: _serialize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_serialize(item) for item in value]
    return value


@dataclass(slots=True)
class AuthorityRequest:
    actor: str
    requested_action: str
    permission_level: PermissionLevel
    approved_scope: list[str] = field(default_factory=list)
    allowed_paths: list[str] = field(default_factory=list)
    forbidden_paths: list[str] = field(default_factory=list)
    allowed_commands: list[str] = field(default_factory=list)
    forbidden_commands: list[str] = field(default_factory=list)
    target_paths: list[str] = field(default_factory=list)
    commands: list[str] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


@dataclass(slots=True)
class AuthorityDecision:
    allowed: bool
    reason: str
    required_approval: bool
    risk_level: RiskLevel
    violations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


@dataclass(slots=True)
class ApprovalRecord:
    status: ApprovalStatus
    approver: str | None = None
    evidence_id: str | None = None
    approved_at: datetime | None = None
    expires_at: datetime | None = None

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


@dataclass(slots=True)
class AgentCapabilityRecord:
    agent: AgentName
    capabilities: set[str]
    availability: AgentCapabilityStatus
    quota_required: bool
    session_required: bool
    shell_access: bool
    file_read: bool
    file_write: bool
    test_execution: bool
    network_access: bool
    secret_access: bool
    runtime_mutation: bool
    telegram_side_effect: bool
    evidence_capability: bool

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


@dataclass(slots=True)
class DelegationRequest:
    task_type: str
    risk_level: RiskLevel
    required_capabilities: list[str]
    agent_availability: dict[str, bool] = field(default_factory=dict)
    quota_state: dict[str, str] = field(default_factory=dict)
    session_state: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


@dataclass(slots=True)
class DelegationDecision:
    primary_agent: str | None
    secondary_agent: str | None
    review_agent: str | None
    fallback_allowed: bool
    human_escalation_required: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


@dataclass(slots=True)
class NormalizedExecutionResult:
    task_id: str
    executor: str
    result_status: ResultStatus
    files_read: list[str] = field(default_factory=list)
    files_modified: list[str] = field(default_factory=list)
    files_created: list[str] = field(default_factory=list)
    commands_executed: list[str] = field(default_factory=list)
    tests_executed: list[str] = field(default_factory=list)
    test_results: dict[str, Any] = field(default_factory=dict)
    evidence_paths: list[str] = field(default_factory=list)
    known_risks: list[str] = field(default_factory=list)
    confirmed: list[str] = field(default_factory=list)
    probable: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)
    approval_required: bool = False

    def to_dict(self) -> dict[str, Any]:
        return _serialize(self)


def enum_values(enum_type: type[StringEnum]) -> list[str]:
    return [item.value for item in enum_type]
