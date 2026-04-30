from fastapi.testclient import TestClient

from app.main import app


def test_api_reviews_seed_request_and_returns_trace():
    client = TestClient(app)

    requests_response = client.get("/api/requests")
    assert requests_response.status_code == 200
    request_id = requests_response.json()[0]["id"]

    review_response = client.post(f"/api/requests/{request_id}/review")

    assert review_response.status_code == 200
    payload = review_response.json()
    assert payload["decision"]["status"] in {"auto_approved", "manual_review", "rejected"}
    assert len(payload["trace"]) == 5
    assert payload["trace"][1]["agent"] == "Policy Retriever Agent"


def test_api_creates_procurement_request():
    client = TestClient(app)

    response = client.post(
        "/api/requests",
        json={
            "request_type": "procurement",
            "employee_id": "E-900",
            "department": "Engineering",
            "category": "Software",
            "amount": 6400,
            "currency": "USD",
            "supplier_id": "S-REVIEW",
            "invoice_id": "INV-API-900",
            "description": "API monitoring platform",
            "has_receipt": True,
            "has_contract": False,
        },
    )

    assert response.status_code == 201
    assert response.json()["department"] == "Engineering"
