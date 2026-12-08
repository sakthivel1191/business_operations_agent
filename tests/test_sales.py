
from unittest.mock import patch
from tools.query_sales_db import query_sales_db

@patch("tools.query_sales_db.execute_query")
def test_query_sales_db(mock_query):

    mock_query.return_value = [
        {"region": "North", "total_sales": 150000}
    ]

    result = query_sales_db("November")

    assert result["success"] is True
    assert result["data"][0]["region"] == "North"
    mock_query.assert_called_once()
