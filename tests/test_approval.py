
from unittest.mock import patch
import pytest
import json

from app.approval import create_pending_action, review_action


@patch("app.approval.execute_query")
def test_create_pending_action(mock_query):

    mock_query.return_value = [{"id": 1}]

    result = create_pending_action(
        "RUN001",
        "draft_email",
        {"recipient": "customer@example.com"}
    )

    assert result == 1

    args = mock_query.call_args
    assert args[0][1][0] == "RUN001"
    assert args[0][1][1] == "draft_email"
    assert json.loads(args[0][1][2]) == {
        "recipient": "customer@example.com"
    }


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
    assert result["reviewer"] == "manager"


@patch("app.approval.execute_query")
def test_reject_action(mock_query):

    mock_query.side_effect = [
        [{
            "id": 2,
            "run_id": "RUN002",
            "status": "PENDING"
        }],
        None,
        None
    ]

    result = review_action(
        2,
        "manager",
        "REJECTED"
    )

    assert result["success"] is True
    assert result["decision"] == "REJECTED"


@patch("app.approval.execute_query")
def test_invalid_decision(mock_query):

    with pytest.raises(ValueError, match="Invalid approval decision"):
        review_action(1, "manager", "MAYBE")

    mock_query.assert_not_called()


@patch("app.approval.execute_query")
def test_pending_action_not_found(mock_query):

    mock_query.return_value = []

    with pytest.raises(ValueError, match="Pending action not found"):
        review_action(99, "manager", "APPROVED")


@patch("app.approval.execute_query")
def test_already_reviewed_action(mock_query):

    mock_query.return_value = [{
        "id": 1,
        "run_id": "RUN001",
        "status": "APPROVED"
    }]

    with pytest.raises(ValueError, match="Action has already been reviewed"):
        review_action(1, "manager", "APPROVED")
