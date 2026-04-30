from __future__ import annotations

from time import perf_counter

from app.core.models import AgentTraceEvent, ComplianceRequest, ReviewResult
from app.core.policy_engine import PolicyEngine


class ComplianceCoordinator:
    def __init__(self, policy_engine: PolicyEngine) -> None:
        self.policy_engine = policy_engine

    def review(self, request: ComplianceRequest) -> ReviewResult:
        started = perf_counter()
        trace: list[AgentTraceEvent] = []

        trace.append(
            AgentTraceEvent(
                agent="Intake Agent",
                action="Normalize request context",
                input=f"{request.request_type}:{request.invoice_id}",
                output=(
                    "Captured employee, department, supplier, amount, receipt, contract, "
                    "and invoice context for long-chain compliance review."
                ),
            )
        )

        policies = self.policy_engine.retrieve_policies(request)
        trace.append(
            AgentTraceEvent(
                agent="Policy Retriever Agent",
                action="Select relevant policy clauses",
                input=f"department={request.department}; category={request.category}; type={request.request_type}",
                output="Retrieved " + ", ".join(policy.code for policy in policies),
            )
        )

        decision = self.policy_engine.evaluate(request)
        trace.append(
            AgentTraceEvent(
                agent="Risk Analyst Agent",
                action="Run compliance tools",
                input="duplicate_invoice, supplier_risk, budget, threshold, receipt, contract",
                output=(
                    f"Found {len(decision.findings)} finding(s), risk score {decision.risk_score}. "
                    + decision.rationale
                ),
            )
        )

        route_output = (
            "Auto-approved because risk is below threshold."
            if decision.status == "auto_approved"
            else "Routed to manual review because one or more controls require human approval."
        )
        trace.append(
            AgentTraceEvent(
                agent="Approval Router Agent",
                action="Choose workflow route",
                input=f"risk_score={decision.risk_score}; status={decision.status}",
                output=route_output,
            )
        )

        trace.append(
            AgentTraceEvent(
                agent="Audit Writer Agent",
                action="Write auditable explanation",
                input="decision, policy citations, findings, routing",
                output=(
                    "Stored trace events, cited policies, and structured findings for audit and KPI reporting."
                ),
            )
        )

        processing_ms = (perf_counter() - started) * 1000
        return ReviewResult(request=request, decision=decision, trace=trace, processing_ms=processing_ms)
