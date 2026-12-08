
from unittest.mock import patch
import pytest
from app.approval import review_action

@patch("app.approval.execute_query")
def test_approve_action(mock_query):

    mock_query.side_effect = [
        [{
            "id": 1,
            "run_id": "RUN001",
            "status": "PENDING"
        }],
        None,
        None
    ]

    result = review_action(
        1,
        "manager",
        "APPROVED"
    )

    assert result["success"] is True
    assert result["decision"] == "APPROVED"

@patch("app.approval.execute_query")
def test_invalid_decision(mock_query):

    with pytest.raises(ValueError):
        review_action(1, "manager", "MAYBE")
