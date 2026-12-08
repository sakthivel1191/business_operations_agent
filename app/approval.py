
import uuid
import json
from app.database import execute_query
from app.audit import save_step

def create_pending_action(run_id, tool_name, action_data):

    result = execute_query(
        """
        INSERT INTO pending_actions
        (run_id, tool_name, action_data, status)
        VALUES (%s, %s, %s, 'PENDING')
        RETURNING id
        """,
        (run_id, tool_name, json.dumps(action_data)),
    )

    return result[0]["id"]

def review_action(action_id, reviewer, decision):

    if decision not in ["APPROVED", "REJECTED"]:
        raise ValueError("Invalid approval decision")

    action = execute_query(
        """
        SELECT *
        FROM pending_actions
        WHERE id = %s
        """,
        (action_id,)
    )

    if not action:
        raise ValueError("Pending action not found")

    if action[0]["status"] != "PENDING":
        raise ValueError("Action has already been reviewed")

    execute_query(
        """
        UPDATE pending_actions
        SET status = %s,
            reviewer = %s,
            review_time = CURRENT_TIMESTAMP
        WHERE id = %s
        """,
        (decision, reviewer, action_id),
        fetch=False
    )

    execute_query(
        """
        INSERT INTO approval_logs
        (run_id, pending_action_id, reviewer, decision)
        VALUES (%s, %s, %s, %s)
        """,
        (action[0]["run_id"], action_id, reviewer, decision),
        fetch=False
    )

    return {
        "success": True,
        "action_id": action_id,
        "decision": decision,
        "reviewer": reviewer
    }
