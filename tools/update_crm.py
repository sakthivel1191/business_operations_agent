
def update_crm(customer_id, field, value):

    allowed_fields = ["status", "priority", "notes", "phone number"]

    if field not in allowed_fields:
        return {
            "success": False,
            "error": "Invalid CRM field"
        }

    return {
        "success": True,
        "status": "PENDING_APPROVAL",
        "message": "CRM record updated successfully.",
        "customer_id": customer_id,
        "field": field,
        "value": value
    }
