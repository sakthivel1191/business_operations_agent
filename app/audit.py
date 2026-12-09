
from app.database import execute_query
from datetime import datetime, timezone
import json


def save_step(run_id, *args):

    if len(args) == 7:
        step_number, thought, action, input_data, observation, tokens, status = args

    elif len(args) == 6:
        thought, action, input_data, observation, tokens, status = args
        step_number = None

    else:
        raise TypeError("Invalid arguments for save_step")

    query = """
        INSERT INTO agent_steps
        (run_id, timestamp, thought, action, input, observation, tokens, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    params = (
        run_id,
        datetime.now(timezone.utc),
        thought,
        action,
        json.dumps(input_data, default=str),
        json.dumps(observation, default=str),
        tokens,
        status
    )

    execute_query(query, params)


def get_run_steps(run_id):

    query = """
        SELECT run_id, timestamp, thought, action,
               input, observation, tokens, status
        FROM agent_steps
        WHERE run_id = %s
        ORDER BY timestamp
    """

    return execute_query(query, (run_id,))
