from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class CallRecord:
    call_id: str
    transcript: str


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    message: str
    evidence: str
    remediation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CallAudit:
    call_id: str
    risk_score: int
    status: str
    findings: tuple[Finding, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "call_id": self.call_id,
            "risk_score": self.risk_score,
            "status": self.status,
            "findings": [finding.to_dict() for finding in self.findings],
        }
