from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.core.agents import ComplianceCoordinator
from app.core.metrics import calculate_metrics
from app.core.models import ComplianceRequest
from app.core.policy_engine import PolicyEngine
from app.db.database import (
    create_approval,
    create_request,
    get_request,
    list_policies,
    list_requests,
    list_trace,
    load_engine_context,
    review_metric_rows,
    save_review,
)

router = APIRouter(prefix="/api")


class RequestCreate(BaseModel):
    request_type: str = Field(pattern="^(expense|procurement)$")
    employee_id: str
    department: str
    category: str
    amount: float = Field(gt=0)
    currency: str = "USD"
    supplier_id: str
    invoice_id: str
    description: str
    has_receipt: bool = True
    has_contract: bool = False


class ApprovalCreate(BaseModel):
    status: str = Field(pattern="^(approved|rejected)$")
    approver: str = Field(min_length=2)
    note: str = Field(min_length=2)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "compliance-agent"}


@router.get("/requests")
def requests() -> list[dict]:
    return [request.to_dict() for request in list_requests()]


@router.post("/requests", status_code=status.HTTP_201_CREATED)
def add_request(payload: RequestCreate) -> dict:
    request = ComplianceRequest(**payload.model_dump())
    return create_request(request).to_dict()


@router.post("/requests/{request_id}/review")
def review_request(request_id: int) -> dict:
    try:
        request = get_request(request_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    budgets, suppliers, invoices = load_engine_context()
    coordinator = ComplianceCoordinator(PolicyEngine(budgets, suppliers, invoices))
    result = coordinator.review(request)
    return save_review(result)


@router.post("/reviews/{review_id}/approval", status_code=status.HTTP_201_CREATED)
def approve_review(review_id: int, payload: ApprovalCreate) -> dict:
    try:
        return create_approval(review_id, payload.status, payload.approver, payload.note)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/reviews/{review_id}/trace")
def trace(review_id: int) -> list[dict]:
    return list_trace(review_id)


@router.get("/metrics")
def metrics() -> dict:
    return calculate_metrics(review_metric_rows())


@router.get("/policies")
def policies() -> list[dict]:
    return list_policies()
