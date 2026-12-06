from __future__ import annotations

from collections.abc import Iterable

from .governance_schema import RiskLevel


RISK_SCORES = {
    "read_only": RiskLevel.LOW,
    "read only": RiskLevel.LOW,
    "documentation": RiskLevel.LOW,
    "isolated_test": RiskLevel.MEDIUM,
    "isolated test": RiskLevel.MEDIUM,
    "isolated_poc": RiskLevel.MEDIUM,
    "isolated poc": RiskLevel.MEDIUM,
    "code_modification": RiskLevel.HIGH,
    "code modification": RiskLevel.HIGH,
    "write_safe_new": RiskLevel.HIGH,
    "write existing": RiskLevel.HIGH,
    "runtime_mutation": RiskLevel.CRITICAL,
    "runtime mutation": RiskLevel.CRITICAL,
    "telegram_side_effect": RiskLevel.CRITICAL,
    "telegram side effect": RiskLevel.CRITICAL,
    "secret_access": RiskLevel.CRITICAL,
    "secret access": RiskLevel.CRITICAL,
    "config_change": RiskLevel.CRITICAL,
    "config change": RiskLevel.CRITICAL,
    "commit": RiskLevel.CRITICAL,
    "push": RiskLevel.CRITICAL,
    "network": RiskLevel.CRITICAL,
    "firewall": RiskLevel.CRITICAL,
    "registry": RiskLevel.CRITICAL,
}

RISK_ORDER = {
    RiskLevel.LOW: 0,
    RiskLevel.MEDIUM: 1,
    RiskLevel.HIGH: 2,
    RiskLevel.CRITICAL: 3,
}


class RiskClassifier:
    def classify(self, labels: str | Iterable[str]) -> RiskLevel:
        if isinstance(labels, str):
            normalized = [labels]
        else:
            normalized = list(labels)
        if not normalized:
            return RiskLevel.LOW

        highest = RiskLevel.LOW
        for label in normalized:
            risk = self._classify_label(label)
            if RISK_ORDER[risk] > RISK_ORDER[highest]:
                highest = risk
        return highest

    def _classify_label(self, label: str) -> RiskLevel:
        key = label.strip().lower().replace("-", "_")
        key = key.replace("_", " ") if key not in RISK_SCORES else key
        return RISK_SCORES.get(key, RiskLevel.MEDIUM)
