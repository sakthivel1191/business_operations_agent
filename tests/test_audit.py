
from unittest.mock import patch
from app.audit import save_step, get_run_steps

@patch("app.audit.execute_query")
def test_save_step(mock_query):

    save_step(
        "RUN001",
        1,
        "Getting sales",
        "query_sales_db",
        {"month": "November"},
        {"success": True},
        100,
        "SUCCESS"
    )

    mock_query.assert_called_once()

@patch("app.audit.execute_query")
def test_get_run_steps(mock_query):

    mock_query.return_value = [
        {"step_number": 1, "status": "SUCCESS"}
    ]

    result = get_run_steps("RUN001")

    assert len(result) == 1
