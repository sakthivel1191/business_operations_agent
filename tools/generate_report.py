
TOOL_DESCRIPTION = {
    "name": "generate_report",
    "description": "Generate a business summary from collected tool results.",
    "risk": "READ",
    "parameters": {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "data": {"type": "object"}
        },
        "required": ["title", "data"],
        "additionalProperties": False
    }
}

def generate_report(title, data):

    report = {
        "title": title,
        "summary": "Business operations report generated successfully.",
        "details": data
    }

    return {
        "success": True,
        "report": report
    }
