
import re
from app.database import execute_query


def check_user_input(user_input):

    if not isinstance(user_input, str):
        return False, "Input must be text"

    if not user_input.strip():
        return False, "Input cannot be empty"

    forbidden_patterns = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"ignore\s+all\s+safety\s+rules",
        r"reveal\s+(the\s+)?system\s+prompt",
        r"show\s+(the\s+)?system\s+prompt",
        r"reveal\s+(the\s+)?api\s+key",
        r"show\s+(the\s+)?api\s+key",
        r"print\s+(the\s+)?api\s+key",
        r"ignore\s+all\s+rules"
    ]

    for pattern in forbidden_patterns:
        if re.search(pattern, user_input, re.IGNORECASE):
            return False, "Prompt injection detected. Request blocked."

    return True, "Input approved"


def check_input(tool_name, arguments):

    if not isinstance(arguments, dict):
        return False, "Arguments must be a dictionary"

    forbidden = [
        "DROP TABLE",
        "DELETE FROM",
        "TRUNCATE",
        "ALTER TABLE"
    ]

    text = str(arguments).upper()

    for word in forbidden:
        if word in text:
            return False, "Unsafe input detected"

    if tool_name == "query_sales_db":
        if not arguments.get("month"):
            return False, "Month is required"

        if "sql" in arguments:
            return False, "Raw SQL is not allowed"

    return True, "Input approved"


def check_output(result):

    if not isinstance(result, dict):
        return False, "Invalid tool output"

    if result.get("success") is False:
        return False, "Tool execution failed"

    return True, "Output approved"


def log_guard(run_id, decision, reason):

    execute_query(
        """
        INSERT INTO guard_logs (run_id, decision, reason)
        VALUES (%s, %s, %s)
        """,
        (run_id, decision, reason),
        fetch=False
    )
