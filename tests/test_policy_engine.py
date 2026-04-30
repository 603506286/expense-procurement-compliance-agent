from app.core.models import ComplianceRequest
from app.core.policy_engine import PolicyEngine


def test_policy_engine_flags_supplier_contract_duplicate_and_budget_risks():
    request = ComplianceRequest(
        request_type="procurement",
        employee_id="E-100",
        department="Engineering",
        category="Software",
        amount=12800,
        currency="USD",
        supplier_id="S-BLOCKED",
        invoice_id="INV-EXISTING",
        description="Annual security scanning platform",
        has_receipt=True,
        has_contract=False,
    )

    engine = PolicyEngine(
        budgets={"Engineering": 5000},
        suppliers={"S-BLOCKED": {"name": "Shadow Vendor", "risk": "blocked"}},
        existing_invoices={"INV-EXISTING"},
    )

    decision = engine.evaluate(request)

    finding_codes = {finding.code for finding in decision.findings}
    assert decision.status == "manual_review"
    assert decision.risk_score >= 85
    assert "SUPPLIER_BLOCKED" in finding_codes
    assert "CONTRACT_REQUIRED" in finding_codes
    assert "DUPLICATE_INVOICE" in finding_codes
    assert "BUDGET_EXCEEDED" in finding_codes
    assert len(decision.policy_citations) >= 4


def test_policy_engine_auto_approves_low_risk_reimbursement():
    request = ComplianceRequest(
        request_type="expense",
        employee_id="E-101",
        department="Sales",
        category="Meals",
        amount=42,
        currency="USD",
        supplier_id="S-TRAVEL",
        invoice_id="INV-NEW",
        description="Client lunch",
        has_receipt=True,
        has_contract=False,
    )

    engine = PolicyEngine(
        budgets={"Sales": 2500},
        suppliers={"S-TRAVEL": {"name": "Travel Desk", "risk": "approved"}},
        existing_invoices=set(),
    )

    decision = engine.evaluate(request)

    assert decision.status == "auto_approved"
    assert decision.risk_score < 30
    assert decision.findings == []
