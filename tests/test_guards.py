
from app.guards import check_input, check_output

def test_valid_sales_input():

    valid, message = check_input(
        "query_sales_db",
        {"month": "November"}
    )

    assert valid is True

def test_raw_sql_rejected():

    valid, message = check_input(
        "query_sales_db",
        {
            "month": "November",
            "sql": "DROP TABLE sales"
        }
    )

    assert valid is False

def test_valid_output():

    valid, message = check_output(
        {"success": True, "data": []}
    )

    assert valid is True

def test_invalid_output():

    valid, message = check_output("invalid")

    assert valid is False
