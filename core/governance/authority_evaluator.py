from __future__ import annotations

from .governance_schema import AuthorityDecision, AuthorityRequest, PermissionLevel, RiskLevel


WRITE_ACTION_TOKENS = {"write", "modify", "create", "delete", "patch", "move", "rename"}


def _normalize_path(path: str) -> str:
    value = path.replace("/", "\\").strip().lower().rstrip("\\")
    return value or "\\"


def _normalize_command(command: str) -> str:
    return " ".join(command.strip().lower().split())


def _in_scope(value: str, scopes: list[str]) -> bool:
    if not scopes:
        return True
    normalized_value = _normalize_path(value)
    for scope in scopes:
        normalized_scope = _normalize_path(scope)
        if normalized_value == normalized_scope:
            return True
        if normalized_value.startswith(normalized_scope + "\\"):
            return True
    return False


class AuthorityEvaluator:
    def evaluate(self, request: AuthorityRequest) -> AuthorityDecision:
        violations: list[str] = []
        is_write_action = self._is_write_action(request.requested_action)

        for path in request.target_paths:
            if self._path_in_forbidden(path, request.forbidden_paths):
                violations.append("FORBIDDEN_PATH")
            elif not _in_scope(path, request.allowed_paths):
                violations.append("OUT_OF_SCOPE_PATH")
            elif is_write_action and not _in_scope(path, request.approved_scope):
                violations.append("OUT_OF_SCOPE_WRITE")

        for command in request.commands:
            normalized_command = _normalize_command(command)
            if self._command_in_scope(normalized_command, request.forbidden_commands):
                violations.append("FORBIDDEN_COMMAND")
            elif request.allowed_commands and not self._command_in_scope(normalized_command, request.allowed_commands):
                violations.append("OUT_OF_SCOPE_COMMAND")

        if request.permission_level == PermissionLevel.READ_ONLY and is_write_action:
            violations.append("READ_ONLY_DENY")

        if violations:
            return AuthorityDecision(
                allowed=False,
                reason=self._reason_for_violations(violations),
                required_approval=False,
                risk_level=request.risk_level,
                violations=violations,
            )

        if request.risk_level in {RiskLevel.HIGH, RiskLevel.CRITICAL}:
            return AuthorityDecision(
                allowed=False,
                reason="HUMAN_APPROVAL_REQUIRED",
                required_approval=True,
                risk_level=request.risk_level,
                violations=[],
            )

        return AuthorityDecision(
            allowed=True,
            reason="ALLOWED",
            required_approval=False,
            risk_level=request.risk_level,
            violations=[],
        )

    def _is_write_action(self, requested_action: str) -> bool:
        action = requested_action.strip().lower()
        return any(token in action for token in WRITE_ACTION_TOKENS)

    def _path_in_forbidden(self, path: str, forbidden_paths: list[str]) -> bool:
        if not forbidden_paths:
            return False
        return _in_scope(path, forbidden_paths)

    def _command_in_scope(self, command: str, allowed_commands: list[str]) -> bool:
        normalized = [_normalize_command(item) for item in allowed_commands]
        return any(command == item or command.startswith(item + " ") for item in normalized)

    def _reason_for_violations(self, violations: list[str]) -> str:
        if "FORBIDDEN_PATH" in violations:
            return "FORBIDDEN_PATH_DENY"
        if "FORBIDDEN_COMMAND" in violations:
            return "FORBIDDEN_COMMAND_DENY"
        if "OUT_OF_SCOPE_WRITE" in violations:
            return "OUT_OF_SCOPE_DENY"
        if "OUT_OF_SCOPE_PATH" in violations or "OUT_OF_SCOPE_COMMAND" in violations:
            return "OUT_OF_SCOPE_DENY"
        if "READ_ONLY_DENY" in violations:
            return "READ_ONLY_DENY"
        return "DENIED"
