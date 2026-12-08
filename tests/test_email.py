
from tools.draft_email import draft_email

def test_draft_email():

    result = draft_email(
        "manager@company.com",
        "Sales Report",
        "Please review the sales report."
    )

    assert result["success"] is True
    assert result["status"] == "PENDING_APPROVAL"
