
from tools.update_crm import update_crm

def test_update_crm():

    result = update_crm(
        "C101",
        "status",
        "Active"
    )

    assert result["success"] is True
    assert result["status"] == "PENDING_APPROVAL"

def test_invalid_crm_field():

    result = update_crm(
        "C101",
        "password",
        "12345"
    )

    assert result["success"] is False
