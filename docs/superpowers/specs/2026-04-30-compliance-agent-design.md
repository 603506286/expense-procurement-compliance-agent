# Enterprise Expense and Procurement Compliance Agent Design

## Core Pain

Finance and procurement teams process many reimbursement and purchase requests by hand. The painful work is not only data entry: reviewers must read policy, check budgets, detect duplicate invoices, validate suppliers, decide whether a contract is required, and leave an auditable reason for each decision. Slow manual review increases employee waiting time, while inconsistent review creates compliance and audit risk.

## MVP Goal

Build a runnable local MVP that demonstrates an agentic compliance workflow for expense reimbursement and procurement requests. The app must show the business problem, execute a full request review, expose the agent's reasoning trace, route risky requests to human approval, and report measurable operational metrics.

## Core Flow

1. A user creates or selects a request.
2. The coordinator agent loads request context from SQLite.
3. Specialist agents run in sequence:
   - Policy Retriever Agent selects relevant policy clauses.
   - Risk Analyst Agent checks amount thresholds, duplicates, budget, supplier status, contract requirement, and receipt requirement.
   - Approval Router Agent decides auto-approve, manual review, or reject.
4. The workflow stores a trace of every agent step and tool result.
5. The UI displays the decision, cited policies, risk findings, approval action, and dashboard metrics.

## Agent Design

This MVP uses deterministic specialist agents rather than calling a hosted model by default. That choice makes the project reliable for review, repeatable in tests, and easier to run without credentials. The architecture still models an Agent system: each agent has a role, receives context, calls tools, returns structured output, and leaves trace events. A future LLM adapter can replace narration or policy selection while keeping the policy engine authoritative.

The reasoning flow is a long-chain workflow: data collection, policy retrieval, multiple tool checks, risk scoring, decision routing, persistence, and metric calculation. It also demonstrates multi-agent collaboration through separate policy, risk, and routing agents coordinated by a single orchestrator.

## Success Metrics

- Auto approval rate
- Manual review rate
- Rejection rate
- Compliance violation count
- Average processing time
- Estimated human minutes saved
- Policy citations per reviewed request

## Safety Controls

- High-risk requests are not auto-approved.
- Every decision includes policy references and trace events.
- Manual approval or rejection requires an approver and note.
- The deterministic policy engine remains the source of truth for compliance checks.
