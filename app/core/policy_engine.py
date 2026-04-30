from __future__ import annotations

from app.core.models import ComplianceDecision, ComplianceFinding, ComplianceRequest, PolicyCitation


DEFAULT_POLICIES = {
    "P-001": PolicyCitation(
        code="P-001",
        title="Receipts are required",
        text="Every reimbursement must include a readable receipt before payment.",
    ),
    "P-002": PolicyCitation(
        code="P-002",
        title="Duplicate invoice prevention",
        text="Invoices already submitted to finance must be blocked from automatic approval.",
    ),
    "P-003": PolicyCitation(
        code="P-003",
        title="Supplier risk control",
        text="Blocked suppliers and suppliers under review require compliance review before commitment.",
    ),
    "P-004": PolicyCitation(
        code="P-004",
        title="Procurement contract threshold",
        text="Procurement requests above 5,000 USD require an attached contract.",
    ),
    "P-005": PolicyCitation(
        code="P-005",
        title="Budget availability",
        text="Requests cannot be auto-approved when the department budget is insufficient.",
    ),
    "P-006": PolicyCitation(
        code="P-006",
        title="Category spending caps",
        text="Meals above 80 USD and travel above 1,500 USD require manual review.",
    ),
    "P-007": PolicyCitation(
        code="P-007",
        title="Amount threshold",
        text="Expenses above 1,000 USD and procurement above 3,000 USD require additional approval.",
    ),
}


class PolicyEngine:
    def __init__(
        self,
        budgets: dict[str, float],
        suppliers: dict[str, dict[str, str]],
        existing_invoices: set[str],
        policies: dict[str, PolicyCitation] | None = None,
    ) -> None:
        self.budgets = budgets
        self.suppliers = suppliers
        self.existing_invoices = existing_invoices
        self.policies = policies or DEFAULT_POLICIES

    def retrieve_policies(self, request: ComplianceRequest) -> list[PolicyCitation]:
        codes = ["P-001", "P-002", "P-003", "P-005", "P-007"]
        if request.request_type == "procurement":
            codes.append("P-004")
        if request.category in {"Meals", "Travel"}:
            codes.append("P-006")
        return [self.policies[code] for code in codes]

    def evaluate(self, request: ComplianceRequest) -> ComplianceDecision:
        findings: list[ComplianceFinding] = []

        if request.request_type == "expense" and not request.has_receipt:
            findings.append(
                ComplianceFinding(
                    code="RECEIPT_REQUIRED",
                    title="Missing receipt",
                    severity="high",
                    message="Expense reimbursements require a readable receipt.",
                    weight=35,
                    policy_code="P-001",
                )
            )

        if request.invoice_id in self.existing_invoices:
            findings.append(
                ComplianceFinding(
                    code="DUPLICATE_INVOICE",
                    title="Duplicate invoice",
                    severity="high",
                    message=f"Invoice {request.invoice_id} already exists in finance records.",
                    weight=30,
                    policy_code="P-002",
                )
            )

        supplier = self.suppliers.get(request.supplier_id, {"name": "Unknown supplier", "risk": "unknown"})
        if supplier.get("risk") == "blocked":
            findings.append(
                ComplianceFinding(
                    code="SUPPLIER_BLOCKED",
                    title="Blocked supplier",
                    severity="high",
                    message=f"{supplier['name']} is blocked and cannot be auto-approved.",
                    weight=35,
                    policy_code="P-003",
                )
            )
        elif supplier.get("risk") in {"review", "unknown"}:
            findings.append(
                ComplianceFinding(
                    code="SUPPLIER_REVIEW",
                    title="Supplier review required",
                    severity="medium",
                    message=f"{supplier['name']} requires procurement review before approval.",
                    weight=18,
                    policy_code="P-003",
                )
            )

        if request.request_type == "procurement" and request.amount > 5000 and not request.has_contract:
            findings.append(
                ComplianceFinding(
                    code="CONTRACT_REQUIRED",
                    title="Contract required",
                    severity="medium",
                    message="Procurement above 5,000 USD requires an attached contract.",
                    weight=20,
                    policy_code="P-004",
                )
            )

        budget = self.budgets.get(request.department, 0)
        if request.amount > budget:
            findings.append(
                ComplianceFinding(
                    code="BUDGET_EXCEEDED",
                    title="Budget exceeded",
                    severity="medium",
                    message=f"{request.department} has {budget:.2f} USD available, below requested amount.",
                    weight=20,
                    policy_code="P-005",
                )
            )

        if request.category == "Meals" and request.amount > 80:
            findings.append(
                ComplianceFinding(
                    code="MEALS_CAP_EXCEEDED",
                    title="Meals cap exceeded",
                    severity="medium",
                    message="Meal reimbursement exceeds the 80 USD policy cap.",
                    weight=15,
                    policy_code="P-006",
                )
            )
        if request.category == "Travel" and request.amount > 1500:
            findings.append(
                ComplianceFinding(
                    code="TRAVEL_CAP_EXCEEDED",
                    title="Travel cap exceeded",
                    severity="medium",
                    message="Travel reimbursement exceeds the 1,500 USD manual-review threshold.",
                    weight=18,
                    policy_code="P-006",
                )
            )

        amount_threshold = 1000 if request.request_type == "expense" else 3000
        if request.amount > amount_threshold:
            findings.append(
                ComplianceFinding(
                    code="AMOUNT_THRESHOLD",
                    title="Amount threshold exceeded",
                    severity="low",
                    message=f"{request.request_type.title()} amount exceeds the {amount_threshold:.0f} USD threshold.",
                    weight=10,
                    policy_code="P-007",
                )
            )

        risk_score = min(100, sum(finding.weight for finding in findings))
        status = "auto_approved" if risk_score < 30 else "manual_review"
        citations = self._citations_for(findings, request)
        rationale = self._build_rationale(status, findings, risk_score)
        return ComplianceDecision(
            status=status,
            risk_score=risk_score,
            rationale=rationale,
            findings=findings,
            policy_citations=citations,
        )

    def _citations_for(
        self, findings: list[ComplianceFinding], request: ComplianceRequest
    ) -> list[PolicyCitation]:
        if not findings:
            return self.retrieve_policies(request)[:2]
        seen: set[str] = set()
        citations: list[PolicyCitation] = []
        for finding in findings:
            if finding.policy_code not in seen:
                citations.append(self.policies[finding.policy_code])
                seen.add(finding.policy_code)
        return citations

    @staticmethod
    def _build_rationale(status: str, findings: list[ComplianceFinding], risk_score: int) -> str:
        if not findings:
            return "No policy violations detected. Request can be auto-approved."
        finding_text = ", ".join(finding.title for finding in findings)
        if status == "manual_review":
            return f"Risk score {risk_score}; manual review required because: {finding_text}."
        return f"Risk score {risk_score}; decision is {status} because: {finding_text}."
