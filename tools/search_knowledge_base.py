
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
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_path, "knowledge_base", "company_policy.txt")

    if not os.path.exists(file_path):
        return {
            "success": False,
            "error": "Knowledge file not found"
        }

    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    stop_words = ["how", "many", "are", "is", "the", "a", "an", "what",
                  "per", "allowed", "receive", "can", "do", "employees"]

    keywords = [
        word.lower().strip("?.!,")
        for word in question.split()
        if word.lower().strip("?.!,") not in stop_words
    ]

    results = []

    for line in content.splitlines():
        if line.strip():
            for word in keywords:
                if word in line.lower():
                    results.append(line.strip())
                    break

    return {
        "success": True,
        "question": question,
        "answer": "\n".join(results) if results else "No relevant policy information found.",
        "results": results
    }
