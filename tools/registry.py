
from tools.query_sales_db import query_sales_db
from tools.search_knowledge_base import search_knowledge_base
from tools.draft_email import draft_email
from tools.update_crm import update_crm
from tools.generate_report import generate_report
from tools.fetch_live_data import fetch_live_data


TOOL_REGISTRY = {

    "query_sales_db": {
        "description": "Get sales information from the PostgreSQL database using month and region.",
        "schema": {
            "type": "object",
            "properties": {
                "month": {
                    "type": "string",
                    "description": "Month to search"
                },
                "region": {
                    "type": "string",
                    "description": "Optional sales region"
                }
            },
            "required": ["month"],
            "additionalProperties": False
        },
        "risk": "READ",
        "function": query_sales_db
    },

    "search_knowledge_base": {
        "description": "Search company policies and knowledge base information.",
        "schema": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "Question to search"
                }
            },
            "required": ["question"],
            "additionalProperties": False
        },
        "risk": "READ",
        "function": search_knowledge_base
    },

    "draft_email": {
        "description": "Create an email draft for human approval.",
        "schema": {
            "type": "object",
            "properties": {
                "recipient": {
                    "type": "string"
                },
                "subject": {
                    "type": "string"
                },
                "body": {
                    "type": "string"
                }
            },
            "required": ["recipient", "subject", "body"],
            "additionalProperties": False
        },
        "risk": "SEND_DELETE",
        "function": draft_email
    },

    "update_crm": {
        "description": "Prepare a CRM record update for human approval.",
        "schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string"
                },
                "field": {
                    "type": "string"
                },
                "value": {
                    "type": "string"
                }
            },
            "required": ["customer_id", "field", "value"],
            "additionalProperties": False
        },
        "risk": "WRITE",
        "function": update_crm
    },

    "generate_report": {
        "description": "Generate a business operations report using a title and collected business data.",
        "schema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Title of the report"
                },
                "data": {
                    "type": "object",
                    "description": "Business data to include in the report"
                }
            },
            "required": ["title", "data"],
            "additionalProperties": False
        },
        "risk": "READ",
        "function": generate_report
    },

    "fetch_live_data": {
        "description": "Fetch live exchange rate information.",
        "schema": {
            "type": "object",
            "properties": {
                "base_currency": {
                    "type": "string"
                },
                "target_currency": {
                    "type": "string"
                }
            },
            "required": ["base_currency", "target_currency"],
            "additionalProperties": False
        },
        "risk": "READ",
        "function": fetch_live_data
    }

}


def get_tool_list():

    tool_list = []

    for tool_name, tool_info in TOOL_REGISTRY.items():

        tool_list.append({
            "name": tool_name,
            "description": tool_info["description"],
            "risk": tool_info["risk"]
        })

    return tool_list
