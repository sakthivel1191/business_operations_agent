
TOOL_DESCRIPTION = {
    "name": "update_crm",
    "description": "Prepare a CRM record update. Changes require human approval.",
    "risk": "WRITE",
    "parameters": {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string"},
            "field": {"type": "string"},
            "value": {"type": "string"}
        },
        "required": ["customer_id", "field", "value"],
        "additionalProperties": False
    }
}

def update_crm(customer_id, field, value):

    allowed_fields = ["status", "priority", "notes"]

    if field not in allowed_fields:
        return {
            "success": False,
            "error": "Invalid CRM field"
        }

    return {
        "success": True,
        "status": "PENDING_APPROVAL",
        "customer_id": customer_id,
        "field": field,
        "value": value
    }
