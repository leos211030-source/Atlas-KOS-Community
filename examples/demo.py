"""Offline demonstration of Atlas-KOS policy decisions."""
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from core.governance.approval_gate import ApprovalGate
from core.governance.authority_evaluator import AuthorityEvaluator
from core.governance.delegation_policy import DelegationPolicy
from core.governance.evidence_contract import EvidenceRecord
from core.governance.governance_schema import (
    AuthorityRequest, DelegationRequest, EvidenceType, PermissionLevel, RiskLevel,
)
from core.governance.result_normalizer import ResultNormalizer
from core.governance.risk_classifier import RiskClassifier


def main():
    risk = RiskClassifier().classify("read_only")
    decision = AuthorityEvaluator().evaluate(AuthorityRequest(
        actor="ATLAS", requested_action="read file",
        permission_level=PermissionLevel.READ_ONLY,
        allowed_paths=[r"C:\example\workspace"],
        target_paths=[r"C:\example\workspace\sample.txt"],
        risk_level=risk,
    ))
    delegation = DelegationPolicy().evaluate(DelegationRequest(
        task_type="LOCAL_DIAGNOSTIC", risk_level=risk,
        required_capabilities=["read", "test"],
    ))
    high_risk = RiskClassifier().classify("code_modification")
    approval = ApprovalGate().evaluate(high_risk)
    with TemporaryDirectory() as tmp:
        artifact = Path(tmp) / "sample.txt"
        artifact.write_text("synthetic example", encoding="utf-8")
        evidence = EvidenceRecord(
            evidence_id="DEMO-E1", task_id="DEMO-1", executor="EXAMPLE",
            reviewer=None, evidence_type=EvidenceType.FILE_HASH,
            source_path=str(artifact), sha256=sha256(artifact.read_bytes()).hexdigest(),
            created_at="2026-01-01T00:00:00Z",
        )
        violations = evidence.validate(verify_hash=True)
    result = ResultNormalizer().normalize({
        "task_id": "DEMO-1", "executor": "EXAMPLE", "result_status": "success",
    })
    print(json.dumps({
        "authority": decision.to_dict(), "delegation": delegation.to_dict(),
        "high_risk_approval": approval.value,
        "evidence_violations": violations, "synthetic_result": result.to_dict(),
    }, indent=2))
    assert decision.allowed and approval.value == "REQUIRED" and not violations


if __name__ == "__main__":
    main()
