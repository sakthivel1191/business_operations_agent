
from tools.generate_report import generate_report

def test_generate_report():

    result = generate_report(
        "Monthly Sales",
        {"total_sales": 500000}
    )

    assert result["success"] is True
    assert result["report"]["title"] == "Monthly Sales"
