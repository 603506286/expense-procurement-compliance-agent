from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ComplianceRequest:
    request_type: str
    employee_id: str
    department: str
    category: str
    amount: float
    currency: str
    supplier_id: str
    invoice_id: str
    description: str
    has_receipt: bool
    has_contract: bool
    id: int | None = None
    created_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PolicyCitation:
    code: str
    title: str
    text: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ComplianceFinding:
    code: str
    title: str
    severity: str
    message: str
    weight: int
    policy_code: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ComplianceDecision:
    status: str
    risk_score: int
    rationale: str
    findings: list[ComplianceFinding] = field(default_factory=list)
    policy_citations: list[PolicyCitation] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "risk_score": self.risk_score,
            "rationale": self.rationale,
            "findings": [finding.to_dict() for finding in self.findings],
            "policy_citations": [citation.to_dict() for citation in self.policy_citations],
        }


@dataclass
class AgentTraceEvent:
    agent: str
    action: str
    input: str
    output: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ReviewResult:
    request: ComplianceRequest
    decision: ComplianceDecision
    trace: list[AgentTraceEvent]
    processing_ms: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "request": self.request.to_dict(),
            "decision": self.decision.to_dict(),
            "trace": [event.to_dict() for event in self.trace],
            "processing_ms": round(self.processing_ms, 2),
        }
