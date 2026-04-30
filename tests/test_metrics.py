from app.core.metrics import calculate_metrics


def test_metrics_calculate_rates_and_saved_minutes():
    reviews = [
        {"status": "auto_approved", "processing_ms": 120, "finding_count": 0, "policy_count": 2},
        {"status": "manual_review", "processing_ms": 250, "finding_count": 3, "policy_count": 4},
        {"status": "rejected", "processing_ms": 210, "finding_count": 5, "policy_count": 5},
    ]

    metrics = calculate_metrics(reviews)

    assert metrics["total_reviews"] == 3
    assert metrics["auto_approval_rate"] == 33.33
    assert metrics["manual_review_rate"] == 33.33
    assert metrics["rejection_rate"] == 33.33
    assert metrics["compliance_violations"] == 8
    assert metrics["avg_processing_ms"] == 193.33
    assert metrics["estimated_minutes_saved"] == 24
