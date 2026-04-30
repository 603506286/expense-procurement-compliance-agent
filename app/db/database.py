from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from app.core.models import AgentTraceEvent, ComplianceRequest, ReviewResult

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "compliance_agent.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS suppliers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                risk TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS budgets (
                department TEXT PRIMARY KEY,
                amount_remaining REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS existing_invoices (
                invoice_id TEXT PRIMARY KEY
            );

            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_type TEXT NOT NULL,
                employee_id TEXT NOT NULL,
                department TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL,
                supplier_id TEXT NOT NULL,
                invoice_id TEXT NOT NULL,
                description TEXT NOT NULL,
                has_receipt INTEGER NOT NULL,
                has_contract INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                decision_status TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                rationale TEXT NOT NULL,
                findings_json TEXT NOT NULL,
                policy_citations_json TEXT NOT NULL,
                processing_ms REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(request_id) REFERENCES requests(id)
            );

            CREATE TABLE IF NOT EXISTS traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                review_id INTEGER NOT NULL,
                step_order INTEGER NOT NULL,
                agent TEXT NOT NULL,
                action TEXT NOT NULL,
                input TEXT NOT NULL,
                output TEXT NOT NULL,
                FOREIGN KEY(review_id) REFERENCES reviews(id)
            );

            CREATE TABLE IF NOT EXISTS approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id INTEGER NOT NULL,
                review_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                approver TEXT NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(request_id) REFERENCES requests(id),
                FOREIGN KEY(review_id) REFERENCES reviews(id)
            );
            """
        )


def seed_db() -> None:
    with get_connection() as connection:
        connection.executemany(
            "INSERT OR IGNORE INTO suppliers (id, name, risk) VALUES (?, ?, ?)",
            [
                ("S-TRAVEL", "Travel Desk", "approved"),
                ("S-APPROVED", "Contoso Office", "approved"),
                ("S-REVIEW", "Northwind Devices", "review"),
                ("S-BLOCKED", "Shadow Vendor", "blocked"),
            ],
        )
        connection.executemany(
            "INSERT OR REPLACE INTO budgets (department, amount_remaining) VALUES (?, ?)",
            [
                ("Engineering", 5000),
                ("Sales", 2500),
                ("Operations", 10000),
                ("Finance", 3500),
            ],
        )
        connection.executemany(
            "INSERT OR IGNORE INTO existing_invoices (invoice_id) VALUES (?)",
            [("INV-EXISTING",), ("INV-DUP-2026",)],
        )
        existing_count = connection.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
        if existing_count == 0:
            for request in sample_requests():
                create_request(request, connection=connection)


def sample_requests() -> list[ComplianceRequest]:
    return [
        ComplianceRequest(
            request_type="expense",
            employee_id="E-101",
            department="Sales",
            category="Meals",
            amount=42,
            currency="USD",
            supplier_id="S-TRAVEL",
            invoice_id="INV-MEAL-101",
            description="Client lunch after renewal meeting",
            has_receipt=True,
            has_contract=False,
        ),
        ComplianceRequest(
            request_type="procurement",
            employee_id="E-205",
            department="Engineering",
            category="Software",
            amount=12800,
            currency="USD",
            supplier_id="S-BLOCKED",
            invoice_id="INV-EXISTING",
            description="Security scanning platform renewal",
            has_receipt=True,
            has_contract=False,
        ),
        ComplianceRequest(
            request_type="procurement",
            employee_id="E-310",
            department="Operations",
            category="Equipment",
            amount=7200,
            currency="USD",
            supplier_id="S-REVIEW",
            invoice_id="INV-SCAN-310",
            description="Warehouse barcode scanners",
            has_receipt=True,
            has_contract=False,
        ),
    ]


def load_engine_context() -> tuple[dict[str, float], dict[str, dict[str, str]], set[str]]:
    with get_connection() as connection:
        budgets = {
            row["department"]: row["amount_remaining"]
            for row in connection.execute("SELECT department, amount_remaining FROM budgets")
        }
        suppliers = {
            row["id"]: {"name": row["name"], "risk": row["risk"]}
            for row in connection.execute("SELECT id, name, risk FROM suppliers")
        }
        invoices = {row["invoice_id"] for row in connection.execute("SELECT invoice_id FROM existing_invoices")}
    return budgets, suppliers, invoices


def create_request(request: ComplianceRequest, connection: sqlite3.Connection | None = None) -> ComplianceRequest:
    owns_connection = connection is None
    conn = connection or get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO requests (
                request_type, employee_id, department, category, amount, currency,
                supplier_id, invoice_id, description, has_receipt, has_contract
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request.request_type,
                request.employee_id,
                request.department,
                request.category,
                request.amount,
                request.currency,
                request.supplier_id,
                request.invoice_id,
                request.description,
                int(request.has_receipt),
                int(request.has_contract),
            ),
        )
        if owns_connection:
            conn.commit()
        return get_request(cursor.lastrowid, connection=conn)
    finally:
        if owns_connection:
            conn.close()


def list_requests() -> list[ComplianceRequest]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM requests ORDER BY id DESC").fetchall()
        return [_request_from_row(row) for row in rows]


def get_request(request_id: int, connection: sqlite3.Connection | None = None) -> ComplianceRequest:
    owns_connection = connection is None
    conn = connection or get_connection()
    try:
        row = conn.execute("SELECT * FROM requests WHERE id = ?", (request_id,)).fetchone()
        if row is None:
            raise KeyError(f"Request {request_id} not found")
        return _request_from_row(row)
    finally:
        if owns_connection:
            conn.close()


def save_review(result: ReviewResult) -> dict[str, Any]:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO reviews (
                request_id, decision_status, risk_score, rationale, findings_json,
                policy_citations_json, processing_ms
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.request.id,
                result.decision.status,
                result.decision.risk_score,
                result.decision.rationale,
                json.dumps([finding.to_dict() for finding in result.decision.findings]),
                json.dumps([citation.to_dict() for citation in result.decision.policy_citations]),
                result.processing_ms,
            ),
        )
        review_id = cursor.lastrowid
        for index, event in enumerate(result.trace, start=1):
            _insert_trace(connection, review_id, index, event)
        connection.commit()
    payload = result.to_dict()
    payload["review_id"] = review_id
    return payload


def create_approval(review_id: int, status: str, approver: str, note: str) -> dict[str, Any]:
    if status not in {"approved", "rejected"}:
        raise ValueError("Approval status must be approved or rejected")
    with get_connection() as connection:
        review = connection.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        if review is None:
            raise KeyError(f"Review {review_id} not found")
        final_status = "auto_approved" if status == "approved" else "rejected"
        connection.execute(
            "UPDATE reviews SET decision_status = ? WHERE id = ?",
            (final_status, review_id),
        )
        cursor = connection.execute(
            """
            INSERT INTO approvals (request_id, review_id, status, approver, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (review["request_id"], review_id, status, approver, note),
        )
        connection.commit()
        return {
            "id": cursor.lastrowid,
            "request_id": review["request_id"],
            "review_id": review_id,
            "status": status,
            "approver": approver,
            "note": note,
        }


def list_trace(review_id: int) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT agent, action, input, output FROM traces WHERE review_id = ? ORDER BY step_order",
            (review_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def review_metric_rows() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT decision_status, findings_json, policy_citations_json, processing_ms
            FROM reviews
            ORDER BY id
            """
        ).fetchall()
        return [
            {
                "status": row["decision_status"],
                "processing_ms": row["processing_ms"],
                "finding_count": len(json.loads(row["findings_json"])),
                "policy_count": len(json.loads(row["policy_citations_json"])),
            }
            for row in rows
        ]


def list_policies() -> list[dict[str, str]]:
    from app.core.policy_engine import DEFAULT_POLICIES

    return [policy.to_dict() for policy in DEFAULT_POLICIES.values()]


def _insert_trace(
    connection: sqlite3.Connection, review_id: int, index: int, event: AgentTraceEvent
) -> None:
    connection.execute(
        """
        INSERT INTO traces (review_id, step_order, agent, action, input, output)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (review_id, index, event.agent, event.action, event.input, event.output),
    )


def _request_from_row(row: sqlite3.Row) -> ComplianceRequest:
    return ComplianceRequest(
        id=row["id"],
        request_type=row["request_type"],
        employee_id=row["employee_id"],
        department=row["department"],
        category=row["category"],
        amount=row["amount"],
        currency=row["currency"],
        supplier_id=row["supplier_id"],
        invoice_id=row["invoice_id"],
        description=row["description"],
        has_receipt=bool(row["has_receipt"]),
        has_contract=bool(row["has_contract"]),
        created_at=row["created_at"],
    )
