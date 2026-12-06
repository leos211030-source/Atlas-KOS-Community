from __future__ import annotations

from hashlib import sha256
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))


from core.governance.evidence_contract import EvidenceRecord  # noqa: E402
from core.governance.governance_schema import EvidenceType  # noqa: E402


class EvidenceContractTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.base = Path(self.tempdir.name)
        self.file_path = self.base / "artifact.txt"
        self.file_path.write_text("atlas evidence", encoding="utf-8")
        self.file_hash = sha256(self.file_path.read_bytes()).hexdigest().upper()

    def tearDown(self):
        self.tempdir.cleanup()

    def _record(self, **overrides) -> EvidenceRecord:
        payload = {
            "evidence_id": "EV-001",
            "task_id": "T20",
            "executor": "ATLAS",
            "reviewer": "USER",
            "evidence_type": EvidenceType.FILE_HASH,
            "source_path": str(self.file_path),
            "sha256": self.file_hash,
            "created_at": "2026-06-28T04:00:00",
            "command": None,
            "exit_code": None,
            "test_count": 2,
            "pass_count": 2,
            "fail_count": 0,
            "runtime_side_effect": False,
            "external_side_effect": False,
            "secret_exposure": False,
        }
        payload.update(overrides)
        return EvidenceRecord(**payload)

    def test_ev_01_valid_sha256(self):
        self.assertEqual(self._record().validate(verify_hash=True), [])

    def test_ev_02_missing_evidence(self):
        record = self._record(source_path=str(self.base / "missing.txt"))
        self.assertIn("MISSING_EVIDENCE", record.validate())

    def test_ev_03_invalid_sha256(self):
        record = self._record(sha256="abc")
        self.assertIn("INVALID_SHA256", record.validate())

    def test_ev_04_missing_source_path(self):
        record = self._record(source_path="")
        self.assertIn("MISSING_SOURCE_PATH", record.validate())

    def test_ev_05_test_count_mismatch(self):
        record = self._record(test_count=3, pass_count=2, fail_count=0)
        self.assertIn("TEST_COUNT_MISMATCH", record.validate())

    def test_ev_06_undeclared_side_effect(self):
        record = self._record(runtime_side_effect=None)
        self.assertIn("UNDECLARED_SIDE_EFFECT", record.validate())


if __name__ == "__main__":
    unittest.main()
