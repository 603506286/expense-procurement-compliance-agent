from app.core.agents import ComplianceCoordinator
from app.core.models import ComplianceRequest
from app.core.policy_engine import PolicyEngine


def test_coordinator_runs_multi_agent_long_chain_trace():
    request = ComplianceRequest(
        request_type="procurement",
        employee_id="E-200",
        department="Operations",
        category="Equipment",
        amount=7200,
        currency="USD",
        supplier_id="S-REVIEW",
        invoice_id="INV-200",
        description="Warehouse scanners",
        has_receipt=True,
        has_contract=False,
    )
    engine = PolicyEngine(
        budgets={"Operations": 10000},
        suppliers={"S-REVIEW": {"name": "Northwind Devices", "risk": "review"}},
        existing_invoices=set(),
    )
    coordinator = ComplianceCoordinator(engine)

    result = coordinator.review(request)

    agent_names = [event.agent for event in result.trace]
    assert result.decision.status == "manual_review"
    assert agent_names == [
        "Intake Agent",
        "Policy Retriever Agent",
        "Risk Analyst Agent",
        "Approval Router Agent",
        "Audit Writer Agent",
    ]
    assert any("long-chain" in event.output.lower() for event in result.trace)
    assert any("manual review" in event.output.lower() for event in result.trace)
