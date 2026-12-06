from __future__ import annotations

from datetime import datetime

from .governance_schema import ApprovalRecord, ApprovalStatus, RiskLevel


APPROVAL_REQUIRED_RISKS = {RiskLevel.HIGH, RiskLevel.CRITICAL}


class ApprovalGate:
    def evaluate(
        self,
        risk_level: RiskLevel,
        approval_record: ApprovalRecord | None = None,
        now: datetime | None = None,
    ) -> ApprovalStatus:
        now = now or datetime.utcnow()

        if risk_level not in APPROVAL_REQUIRED_RISKS:
            return ApprovalStatus.NOT_REQUIRED
        if approval_record is None:
            return ApprovalStatus.REQUIRED
        if approval_record.status == ApprovalStatus.DENIED:
            return ApprovalStatus.DENIED
        if approval_record.expires_at is not None and approval_record.expires_at <= now:
            return ApprovalStatus.EXPIRED
        if approval_record.status == ApprovalStatus.APPROVED:
            return ApprovalStatus.APPROVED
        return ApprovalStatus.REQUIRED
