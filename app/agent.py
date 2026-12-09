
import os
import json
import uuid
from datetime import datetime, timezone

from dotenv import load_dotenv
from openai import OpenAI

from tools.registry import TOOL_REGISTRY
from app.database import get_connection
from app.guards import (
    check_input,
    check_output,
    check_user_input,
    log_guard
)
from app.audit import save_step
from app.approval import create_pending_action

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "8"))
TOKEN_BUDGET = int(os.getenv("TOKEN_BUDGET", "10000"))

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY
)

SYSTEM_PROMPT = """
You are a Business Operations AI Agent.

You help users with sales, company policies, emails, CRM updates,
reports and live information.

Use the available tools when required.

Never create SQL queries yourself.
Never invent tool results.
Do not send emails directly.
Do not update CRM records directly.
Use tools only with valid input.
Give a clear final answer when the task is complete.
"""


def get_tool_definitions():
    definitions = []

    for tool_name, tool_info in TOOL_REGISTRY.items():
        definitions.append({
            "type": "function",
            "function": {
                "name": tool_name,
                "description": tool_info["description"],
                "parameters": tool_info["schema"]
            }
        })

    return definitions


def create_run():
    run_id = str(uuid.uuid4())

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO agent_runs (run_id, status, created_at)
        VALUES (%s, %s, %s)
        """,
        (run_id, "RUNNING", datetime.now(timezone.utc))
    )

    connection.commit()
    cursor.close()
    connection.close()

    return run_id


def update_run_status(run_id, status):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE agent_runs
        SET status = %s
        WHERE run_id = %s
        """,
        (status, run_id)
    )

    connection.commit()
    cursor.close()
    connection.close()


def save_agent_state(run_id, state):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE agent_runs
        SET state = %s
        WHERE run_id = %s
        """,
        (json.dumps(state, default=str), run_id)
    )

    connection.commit()
    cursor.close()
    connection.close()


def load_agent_state(run_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT state, status
        FROM agent_runs
        WHERE run_id = %s
        """,
        (run_id,)
    )

    result = cursor.fetchone()

    cursor.close()
    connection.close()

    if not result:
        return None, None

    state = result[0]

    if isinstance(state, str):
        state = json.loads(state)

    return state, result[1]


def estimate_tokens(messages):
    return sum(
        len(str(message.get("content", ""))) // 4 + 1
        for message in messages
    )


def get_tool_result(tool_name, arguments):
    tool_info = TOOL_REGISTRY.get(tool_name)

    if not tool_info:
        return {
            "success": False,
            "error": "Tool not found"
        }

    tool_function = tool_info["function"]

    try:
        result = tool_function(**arguments)

        output_ok, output_reason = check_output(result)

        if not output_ok:
            return {
                "success": False,
                "error": output_reason
            }

        if result.get("success") is False:
            return {
                "success": False,
                "error": result.get("error", "Tool execution failed")
            }

        return {
            "success": True,
            "result": result
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def execute_tool(
    run_id,
    tool_name,
    arguments,
    messages,
    state,
    tool_call_id
):
    tool_info = TOOL_REGISTRY.get(tool_name)

    if not tool_info:
        return {
            "success": False,
            "error": "Tool not found"
        }

    risk = tool_info["risk"]

    input_ok, input_reason = check_input(tool_name, arguments)

    if not input_ok:
        log_guard(run_id, "BLOCKED", input_reason)

        save_step(
            run_id,
            "Input rejected by guard",
            tool_name,
            arguments,
            {"error": input_reason},
            state["tokens"],
            "BLOCKED"
        )

        return {
            "success": False,
            "error": input_reason
        }

    if risk in ["WRITE", "SEND_DELETE"]:
        action_id = create_pending_action(
            run_id,
            tool_name,
            arguments
        )

        state["pending_action_id"] = action_id
        state["pending_tool"] = tool_name
        state["pending_arguments"] = arguments
        state["pending_tool_call_id"] = tool_call_id
        state["messages"] = messages

        save_agent_state(run_id, state)
        update_run_status(run_id, "PAUSED")

        save_step(
            run_id,
            "Waiting for human approval",
            tool_name,
            arguments,
            {
                "action_id": action_id,
                "status": "PENDING_APPROVAL"
            },
            state["tokens"],
            "PAUSED"
        )

        return {
            "success": False,
            "paused": True,
            "action_id": action_id,
            "message": "Human approval required"
        }

    result = get_tool_result(tool_name, arguments)

    save_step(
        run_id,
        "Executing read tool",
        tool_name,
        arguments,
        result,
        state["tokens"],
        "COMPLETED" if result["success"] else "FAILED"
    )

    return result


def run_agent_loop(run_id, state):
    messages = state["messages"]
    total_tokens = state.get("tokens", 0)
    tools = get_tool_definitions()

    for iteration in range(MAX_ITERATIONS):
        current_tokens = estimate_tokens(messages)

        if total_tokens + current_tokens > TOKEN_BUDGET:
            state["tokens"] = total_tokens
            state["final_answer"] = "Agent token budget reached."
            save_agent_state(run_id, state)
            update_run_status(run_id, "TOKEN_LIMIT_REACHED")

            return {
                "run_id": run_id,
                "status": "TOKEN_LIMIT_REACHED",
                "message": "Agent token budget reached",
                "tokens": total_tokens
            }

        response = client.chat.completions.create(
            model=OPENROUTER_MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            parallel_tool_calls=False
        )

        assistant_message = response.choices[0].message

        used_tokens = 0

        if response.usage:
            used_tokens = response.usage.total_tokens

        total_tokens += used_tokens
        state["tokens"] = total_tokens

        assistant_content = assistant_message.content or ""

        message_data = {
            "role": "assistant",
            "content": assistant_content
        }

        if assistant_message.tool_calls:
            message_data["tool_calls"] = [
                tool_call.model_dump()
                for tool_call in assistant_message.tool_calls
            ]

        messages.append(message_data)
        state["messages"] = messages

        if total_tokens > TOKEN_BUDGET:
            state["final_answer"] = "Agent token budget reached."
            save_agent_state(run_id, state)
            update_run_status(run_id, "TOKEN_LIMIT_REACHED")

            return {
                "run_id": run_id,
                "status": "TOKEN_LIMIT_REACHED",
                "message": "Agent token budget reached",
                "tokens": total_tokens
            }

        if not assistant_message.tool_calls:
            final_answer = assistant_content

            state["messages"] = messages
            state["tokens"] = total_tokens
            state["final_answer"] = final_answer

            save_agent_state(run_id, state)
            update_run_status(run_id, "COMPLETED")

            return {
                "run_id": run_id,
                "status": "COMPLETED",
                "answer": final_answer,
                "tokens": total_tokens,
                "iterations": iteration + 1
            }

        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )
            except json.JSONDecodeError:
                arguments = {}

            result = execute_tool(
                run_id,
                tool_name,
                arguments,
                messages,
                state,
                tool_call.id
            )

            if result.get("paused"):
                return {
                    "run_id": run_id,
                    "status": "PAUSED",
                    "action_id": result["action_id"],
                    "message": result["message"],
                    "tokens": total_tokens
                }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, default=str)
            })

            state["messages"] = messages
            state["tokens"] = total_tokens

            save_agent_state(run_id, state)

    state["final_answer"] = "Maximum agent iterations reached."
    save_agent_state(run_id, state)
    update_run_status(run_id, "MAX_ITERATIONS_REACHED")

    return {
        "run_id": run_id,
        "status": "MAX_ITERATIONS_REACHED",
        "message": "Maximum agent iterations reached",
        "tokens": total_tokens
    }


def prepare_agent_run(user_input):

    if not isinstance(user_input, str) or not user_input.strip():
        return {
            "status": "FAILED",
            "message": "Please enter a valid question"
        }

    input_ok, input_reason = check_user_input(user_input)

    run_id = create_run()

    if not input_ok:
        state = {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            "tokens": 0,
            "pending_action_id": None,
            "pending_tool": None,
            "pending_arguments": None,
            "pending_tool_call_id": None,
            "final_answer": input_reason
        }

        save_agent_state(run_id, state)
        log_guard(run_id, "BLOCKED", input_reason)
        update_run_status(run_id, "BLOCKED")

        return {
            "run_id": run_id,
            "status": "BLOCKED",
            "message": input_reason,
            "tokens": 0
        }

    input_ok, input_reason = check_input(
        "user_input",
        {"text": user_input}
    )

    if not input_ok:
        state = {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            "tokens": 0,
            "pending_action_id": None,
            "pending_tool": None,
            "pending_arguments": None,
            "pending_tool_call_id": None,
            "final_answer": input_reason
        }

        save_agent_state(run_id, state)
        log_guard(run_id, "BLOCKED", input_reason)
        update_run_status(run_id, "BLOCKED")

        return {
            "run_id": run_id,
            "status": "BLOCKED",
            "message": input_reason,
            "tokens": 0
        }

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_input
        }
    ]

    state = {
        "messages": messages,
        "tokens": 0,
        "pending_action_id": None,
        "pending_tool": None,
        "pending_arguments": None,
        "pending_tool_call_id": None,
        "final_answer": None
    }

    save_agent_state(run_id, state)

    return {
        "run_id": run_id,
        "status": "RUNNING",
        "tokens": 0
    }


def run_agent_background(run_id):
    try:
        state, run_status = load_agent_state(run_id)

        if not state or run_status != "RUNNING":
            return

        run_agent_loop(run_id, state)

    except Exception as error:
        update_run_status(run_id, "FAILED")

        state, status = load_agent_state(run_id)

        if state:
            state["final_answer"] = str(error)
            save_agent_state(run_id, state)


def execute_agent(user_input):
    prepared = prepare_agent_run(user_input)

    if not prepared.get("run_id"):
        return prepared

    if prepared.get("status") == "BLOCKED":
        return prepared

    run_id = prepared["run_id"]
    state, status = load_agent_state(run_id)

    return run_agent_loop(run_id, state)


def resume_agent(run_id, approved):
    state, run_status = load_agent_state(run_id)

    if not state:
        return {
            "status": "FAILED",
            "message": "Run not found"
        }

    if run_status != "PAUSED":
        return {
            "status": "FAILED",
            "message": "This run is not waiting for approval"
        }

    action_id = state.get("pending_action_id")

    if not action_id:
        return {
            "status": "FAILED",
            "message": "Pending action not found"
        }

    tool_name = state.get("pending_tool")
    arguments = state.get("pending_arguments")
    tool_call_id = state.get("pending_tool_call_id")

    if not tool_call_id:
        update_run_status(run_id, "FAILED")

        return {
            "run_id": run_id,
            "status": "FAILED",
            "message": "Original tool call ID not found"
        }

    if not approved:
        messages = state["messages"]

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": json.dumps({
                "success": False,
                "error": "Action rejected by reviewer"
            })
        })

        state["messages"] = messages
        state["pending_action_id"] = None
        state["pending_tool"] = None
        state["pending_arguments"] = None
        state["pending_tool_call_id"] = None
        state["final_answer"] = "Action rejected by reviewer."

        save_agent_state(run_id, state)
        update_run_status(run_id, "REJECTED")

        save_step(
            run_id,
            "Human rejected pending action",
            tool_name,
            {"action_id": action_id},
            {"status": "REJECTED"},
            state["tokens"],
            "REJECTED"
        )

        return {
            "run_id": run_id,
            "status": "REJECTED",
            "message": "Action rejected"
        }

    tool_info = TOOL_REGISTRY.get(tool_name)

    if not tool_info:
        update_run_status(run_id, "FAILED")

        return {
            "run_id": run_id,
            "status": "FAILED",
            "message": "Tool not found"
        }

    result = get_tool_result(tool_name, arguments)

    if not result["success"]:
        update_run_status(run_id, "FAILED")

        save_step(
            run_id,
            "Approved tool execution failed",
            tool_name,
            arguments,
            result,
            state["tokens"],
            "FAILED"
        )

        return {
            "run_id": run_id,
            "status": "FAILED",
            "message": result["error"]
        }

    messages = state["messages"]

    messages.append({
        "role": "tool",
        "tool_call_id": tool_call_id,
        "content": json.dumps(result, default=str)
    })

    state["messages"] = messages
    state["pending_action_id"] = None
    state["pending_tool"] = None
    state["pending_arguments"] = None
    state["pending_tool_call_id"] = None
    state["last_approved_result"] = result

    save_agent_state(run_id, state)

    save_step(
        run_id,
        "Human approved pending action",
        tool_name,
        arguments,
        result,
        state["tokens"],
        "APPROVED"
    )

    update_run_status(run_id, "RUNNING")

    return run_agent_loop(run_id, state)


def resume_agent_background(run_id, approved):
    try:
        return resume_agent(run_id, approved)

    except Exception as error:
        update_run_status(run_id, "FAILED")

        state, status = load_agent_state(run_id)

        if state:
            state["final_answer"] = str(error)
            save_agent_state(run_id, state)
