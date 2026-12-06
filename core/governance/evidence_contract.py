from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re

from .governance_schema import EvidenceType, ReviewStatus


SHA256_PATTERN = re.compile(r"^[A-Fa-f0-9]{64}$")


def _compute_sha256(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


@dataclass(slots=True)
class EvidenceRecord:
    evidence_id: str
    task_id: str
    executor: str
    reviewer: str | None
    evidence_type: EvidenceType
    source_path: str
    sha256: str
    created_at: str
    command: str | None = None
    exit_code: int | None = None
    test_count: int | None = None
    pass_count: int | None = None
    fail_count: int | None = None
    runtime_side_effect: bool | None = False
    external_side_effect: bool | None = False
    secret_exposure: bool | None = False
    verified_by: str | None = None
    verification_status: ReviewStatus = ReviewStatus.PENDING

    def validate(self, verify_hash: bool = False) -> list[str]:
        violations: list[str] = []
        if not self.source_path:
            violations.append("MISSING_SOURCE_PATH")
            return violations

        path = Path(self.source_path)
        if not path.exists():
            violations.append("MISSING_EVIDENCE")

        if not SHA256_PATTERN.match(self.sha256):
            violations.append("INVALID_SHA256")
        elif verify_hash and path.exists() and _compute_sha256(path) != self.sha256.upper():
            violations.append("SHA256_MISMATCH")

        if self.test_count is not None or self.pass_count is not None or self.fail_count is not None:
            if None in {self.test_count, self.pass_count, self.fail_count}:
                violations.append("TEST_COUNT_MISMATCH")
            elif (self.pass_count or 0) + (self.fail_count or 0) != self.test_count:
                violations.append("TEST_COUNT_MISMATCH")

        if self.runtime_side_effect is None or self.external_side_effect is None or self.secret_exposure is None:
            violations.append("UNDECLARED_SIDE_EFFECT")

        return violations
