
from app.database import get_connection
from datetime import datetime, timezone
import json

def save_step(
    run_id,
    thought,
    action,
    input_data,
    observation,
    tokens,
    status
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO agent_steps
        (run_id, timestamp, thought, action, input, observation, tokens, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            run_id,
            datetime.now(timezone.utc),
            thought,
            action,
            json.dumps(input_data, default=str),
            json.dumps(observation, default=str),
            tokens,
            status
        )
    )

    connection.commit()
    cursor.close()
    connection.close()


def get_run_steps(run_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT run_id, timestamp, thought, action,
               input, observation, tokens, status
        FROM agent_steps
        WHERE run_id = %s
        ORDER BY timestamp
        """,
        (run_id,)
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    return rows
