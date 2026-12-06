from __future__ import annotations

from typing import Any

from .governance_schema import NormalizedExecutionResult, ResultStatus


REQUIRED_FIELDS = {"task_id", "executor", "result_status"}
STATUS_ALIASES = {
    "success": ResultStatus.COMPLETED,
    "completed": ResultStatus.COMPLETED,
    "ok": ResultStatus.COMPLETED,
    "passed": ResultStatus.COMPLETED,
    "failed": ResultStatus.FAILED,
    "error": ResultStatus.FAILED,
    "blocked": ResultStatus.BLOCKED,
    "denied": ResultStatus.BLOCKED,
    "partially_completed": ResultStatus.PARTIALLY_COMPLETED,
    "partial": ResultStatus.PARTIALLY_COMPLETED,
    "human_decision_required": ResultStatus.HUMAN_DECISION_REQUIRED,
    "approval_required": ResultStatus.HUMAN_DECISION_REQUIRED,
}


class ResultNormalizer:
    def normalize(self, payload: dict[str, Any]) -> NormalizedExecutionResult:
        missing = [field for field in REQUIRED_FIELDS if not payload.get(field)]
        if missing:
            raise ValueError(f"MISSING_REQUIRED_FIELD:{','.join(sorted(missing))}")

        result_status = self._normalize_status(str(payload["result_status"]))
        return NormalizedExecutionResult(
            task_id=str(payload["task_id"]),
            executor=str(payload["executor"]),
            result_status=result_status,
            files_read=self._as_list(payload.get("files_read")),
            files_modified=self._as_list(payload.get("files_modified")),
            files_created=self._as_list(payload.get("files_created")),
            commands_executed=self._as_list(payload.get("commands_executed")),
            tests_executed=self._as_list(payload.get("tests_executed")),
            test_results=dict(payload.get("test_results") or {}),
            evidence_paths=self._as_list(payload.get("evidence_paths")),
            known_risks=self._as_list(payload.get("known_risks")),
            confirmed=self._as_list(payload.get("confirmed")),
            probable=self._as_list(payload.get("probable")),
            unknown=self._as_list(payload.get("unknown")),
            approval_required=bool(payload.get("approval_required", False)),
        )

    def _normalize_status(self, raw_status: str) -> ResultStatus:
        key = raw_status.strip().lower().replace(" ", "_")
        if key in STATUS_ALIASES:
            return STATUS_ALIASES[key]
        try:
            return ResultStatus(raw_status.strip().upper())
        except ValueError as exc:
            raise ValueError(f"UNSUPPORTED_STATUS:{raw_status}") from exc

    def _as_list(self, value: Any) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value]
        if isinstance(value, tuple):
            return [str(item) for item in value]
        return [str(value)]
