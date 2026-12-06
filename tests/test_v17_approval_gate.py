from __future__ import annotations

from datetime import datetime, timedelta
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.approval_gate import ApprovalGate  # noqa: E402
from core.governance.governance_schema import ApprovalRecord, ApprovalStatus, RiskLevel  # noqa: E402


class ApprovalGateTests(unittest.TestCase):
    def setUp(self):
        self.gate = ApprovalGate()
        self.now = datetime(2026, 6, 28, 4, 0, 0)

    def test_ap_01_no_approval_required(self):
        self.assertEqual(self.gate.evaluate(RiskLevel.LOW, now=self.now), ApprovalStatus.NOT_REQUIRED)

    def test_ap_02_approval_missing(self):
        self.assertEqual(self.gate.evaluate(RiskLevel.HIGH, now=self.now), ApprovalStatus.REQUIRED)

    def test_ap_03_approval_approved(self):
        record = ApprovalRecord(
            status=ApprovalStatus.APPROVED,
            approver="USER",
            approved_at=self.now - timedelta(minutes=5),
            expires_at=self.now + timedelta(minutes=30),
        )
        self.assertEqual(self.gate.evaluate(RiskLevel.HIGH, approval_record=record, now=self.now), ApprovalStatus.APPROVED)

    def test_ap_04_approval_denied(self):
        record = ApprovalRecord(status=ApprovalStatus.DENIED, approver="USER")
        self.assertEqual(self.gate.evaluate(RiskLevel.CRITICAL, approval_record=record, now=self.now), ApprovalStatus.DENIED)

    def test_ap_05_approval_expired(self):
        record = ApprovalRecord(
            status=ApprovalStatus.APPROVED,
            approver="USER",
            approved_at=self.now - timedelta(hours=1),
            expires_at=self.now - timedelta(minutes=1),
        )
        self.assertEqual(self.gate.evaluate(RiskLevel.HIGH, approval_record=record, now=self.now), ApprovalStatus.EXPIRED)


if __name__ == "__main__":
    unittest.main()
