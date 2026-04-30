from __future__ import annotations

from typing import Any


def calculate_metrics(reviews: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(reviews)
    if total == 0:
        return {
            "total_reviews": 0,
            "auto_approval_rate": 0,
            "manual_review_rate": 0,
            "rejection_rate": 0,
            "compliance_violations": 0,
            "avg_processing_ms": 0,
            "estimated_minutes_saved": 0,
            "avg_policy_citations": 0,
        }

    statuses = [review["status"] for review in reviews]
    violations = sum(int(review.get("finding_count", 0)) for review in reviews)
    avg_processing = sum(float(review.get("processing_ms", 0)) for review in reviews) / total
    avg_policy_citations = sum(int(review.get("policy_count", 0)) for review in reviews) / total

    return {
        "total_reviews": total,
        "auto_approval_rate": _rate(statuses, "auto_approved"),
        "manual_review_rate": _rate(statuses, "manual_review"),
        "rejection_rate": _rate(statuses, "rejected"),
        "compliance_violations": violations,
        "avg_processing_ms": round(avg_processing, 2),
        "estimated_minutes_saved": total * 8,
        "avg_policy_citations": round(avg_policy_citations, 2),
    }


def _rate(statuses: list[str], target: str) -> float:
    return round((statuses.count(target) / len(statuses)) * 100, 2)
