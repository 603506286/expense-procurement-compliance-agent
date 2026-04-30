# Compliance Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a runnable full-stack MVP for an enterprise expense and procurement compliance Agent.

**Architecture:** FastAPI serves JSON APIs and a static single-page app. SQLite stores sample business data, requests, agent traces, and approvals. Deterministic specialist agents coordinate policy retrieval, risk analysis, routing, and metrics.

**Tech Stack:** Python 3.11+, FastAPI, Uvicorn, SQLite, Pytest, vanilla HTML/CSS/JavaScript.

---

### Task 1: Tests

**Files:**
- Create: `tests/test_policy_engine.py`
- Create: `tests/test_agent_workflow.py`
- Create: `tests/test_metrics.py`
- Create: `tests/test_api.py`

- [ ] Write tests covering policy findings, multi-agent traces, dashboard metrics, and API review flow.
- [ ] Run `python -m pytest -q`; expected result before implementation is import failure because app modules do not exist.

### Task 2: Backend Domain

**Files:**
- Create: `app/core/models.py`
- Create: `app/core/policy_engine.py`
- Create: `app/core/agents.py`
- Create: `app/core/metrics.py`

- [ ] Implement dataclasses for requests, findings, decisions, and trace events.
- [ ] Implement policy checks for duplicate invoices, supplier risk, amount thresholds, contract requirement, receipt requirement, budget, and category caps.
- [ ] Implement specialist agents and coordinator orchestration.
- [ ] Implement metrics aggregation.

### Task 3: Persistence and API

**Files:**
- Create: `app/db/database.py`
- Create: `app/db/seed.py`
- Create: `app/api/routes.py`
- Create: `app/main.py`

- [ ] Create SQLite schema and seed data.
- [ ] Add APIs for requests, request creation, review execution, approval decisions, traces, policies, and metrics.
- [ ] Serve static UI from FastAPI.

### Task 4: Web UI

**Files:**
- Create: `app/static/index.html`
- Create: `app/static/styles.css`
- Create: `app/static/app.js`

- [ ] Build a dense operational dashboard, not a marketing landing page.
- [ ] Include visible sections for core pain, long-chain/multi-agent flow, request intake, decision panel, trace, and metrics.
- [ ] Add enough interaction to create requests, run review, and approve/reject manual-review items.

### Task 5: Verification

- [ ] Run `python -m pytest -q`.
- [ ] Run FastAPI locally with `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`.
- [ ] Confirm `/api/health`, `/api/metrics`, and the static page respond.
