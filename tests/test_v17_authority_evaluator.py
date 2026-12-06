from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.authority_evaluator import AuthorityEvaluator  # noqa: E402
from core.governance.governance_schema import AuthorityRequest, PermissionLevel, RiskLevel  # noqa: E402


class AuthorityEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.evaluator = AuthorityEvaluator()

    def test_au_01_allowed_read(self):
        request = AuthorityRequest(
            actor="ATLAS",
            requested_action="read file",
            permission_level=PermissionLevel.READ_ONLY,
            approved_scope=[r"C:\example\workspace\MD\AUDIT"],
            allowed_paths=[r"C:\example\workspace\MD\AUDIT"],
            target_paths=[r"C:\example\workspace\MD\AUDIT\example_report.md"],
            risk_level=RiskLevel.LOW,
        )
        decision = self.evaluator.evaluate(request)
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.reason, "ALLOWED")

    def test_au_02_forbidden_path_denied(self):
        request = AuthorityRequest(
            actor="ATLAS",
            requested_action="read file",
            permission_level=PermissionLevel.READ_ONLY,
            allowed_paths=[r"C:\example\workspace"],
            forbidden_paths=[r"C:\example\workspace\config"],
            target_paths=[r"C:\example\workspace\config\secret.json"],
            risk_level=RiskLevel.LOW,
        )
        decision = self.evaluator.evaluate(request)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "FORBIDDEN_PATH_DENY")

    def test_au_03_forbidden_command_denied(self):
        request = AuthorityRequest(
            actor="ATLAS",
            requested_action="run command",
            permission_level=PermissionLevel.READ_ONLY,
            allowed_commands=["python -m unittest"],
            forbidden_commands=["git push"],
            commands=["git push origin main"],
            risk_level=RiskLevel.LOW,
        )
        decision = self.evaluator.evaluate(request)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "FORBIDDEN_COMMAND_DENY")

    def test_au_04_high_risk_requires_approval(self):
        request = AuthorityRequest(
            actor="ATLAS",
            requested_action="modify docs",
            permission_level=PermissionLevel.WRITE_SAFE_NEW,
            approved_scope=[r"C:\example\workspace\MD\AUDIT"],
            allowed_paths=[r"C:\example\workspace\MD\AUDIT"],
            target_paths=[r"C:\example\workspace\MD\AUDIT\new_report.md"],
            risk_level=RiskLevel.HIGH,
        )
        decision = self.evaluator.evaluate(request)
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.required_approval)
        self.assertEqual(decision.reason, "HUMAN_APPROVAL_REQUIRED")

    def test_au_05_out_of_scope_write_denied(self):
        request = AuthorityRequest(
            actor="ATLAS",
            requested_action="write file",
            permission_level=PermissionLevel.WRITE_SAFE_NEW,
            approved_scope=[r"C:\example\workspace\core\governance"],
            allowed_paths=[r"C:\example\workspace"],
            target_paths=[r"C:\example\workspace\core\bridge\task_dispatcher.py"],
            risk_level=RiskLevel.MEDIUM,
        )
        decision = self.evaluator.evaluate(request)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "OUT_OF_SCOPE_DENY")


if __name__ == "__main__":
    unittest.main()
