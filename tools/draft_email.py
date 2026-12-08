
TOOL_DESCRIPTION = {
    "name": "draft_email",
    "description": "Prepare a business email draft. Sending requires human approval.",
    "risk": "SEND_DELETE",
    "parameters": {
        "type": "object",
        "properties": {
            "recipient": {"type": "string"},
            "subject": {"type": "string"},
            "body": {"type": "string"}
        },
        "required": ["recipient", "subject", "body"],
        "additionalProperties": False
    }
}

def draft_email(recipient, subject, body):

    return {
        "success": True,
        "status": "PENDING_APPROVAL",
        "email": {
            "recipient": recipient,
            "subject": subject,
            "body": body
        },
        "message": "Email draft created. Human approval is required before mock sending."
    }
