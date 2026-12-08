
import os

TOOL_DESCRIPTION = {
    "name": "search_knowledge_base",
    "description": "Search company policy documents and return relevant information.",
    "risk": "READ",
    "parameters": {
        "type": "object",
        "properties": {
            "question": {
                "type": "string"
            }
        },
        "required": ["question"],
        "additionalProperties": False
    }
}

def search_knowledge_base(question):

    file_path = "knowledge_base/company_policy.txt"

    if not os.path.exists(file_path):
        return {"success": False, "error": "Knowledge file not found"}

    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    keywords = question.lower().split()

    lines = content.splitlines()

    results = []

    for line in lines:
        if any(word in line.lower() for word in keywords):
            if line.strip():
                results.append(line.strip())

    return {
        "success": True,
        "question": question,
        "results": results
    }

