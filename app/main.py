
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

from app.agent import (
    prepare_agent_run,
    run_agent_background,
    resume_agent_background,
    resume_agent
)
from app.approval import review_action
from app.database import execute_query
from app.audit import get_run_steps
from tools.registry import get_tool_list

app = FastAPI(
    title="Business Operations AI Agent",
    description="AI agent for business operations with human approval",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class GoalRequest(BaseModel):
    goal: str


class ReviewRequest(BaseModel):
    reviewer: str


@app.get("/")
def home():
    return {
        "message": "Business Operations AI Agent is running"
    }


@app.get("/tools")
def list_tools():
    return get_tool_list()


@app.post("/run")
def run_agent(
    request: GoalRequest,
    background_tasks: BackgroundTasks
):
    try:
        prepared = prepare_agent_run(request.goal)

        if not prepared.get("run_id"):
            return prepared

        background_tasks.add_task(
            run_agent_background,
            prepared["run_id"]
        )

        return prepared

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


def get_action_run(action_id):
    result = execute_query(
        """
        SELECT run_id
        FROM pending_actions
        WHERE id = %s
        """,
        (action_id,)
    )

    if not result:
        raise ValueError("Action not found")

    return result[0]["run_id"]


@app.post("/approve/{action_id}")
def approve(
    action_id: int,
    request: ReviewRequest,
    background_tasks: BackgroundTasks
):
    try:
        run_id = get_action_run(action_id)

        review_action(
            action_id,
            request.reviewer,
            "APPROVED"
        )

        background_tasks.add_task(
            resume_agent_background,
            run_id,
            True
        )

        return {
            "run_id": run_id,
            "status": "RUNNING",
            "message": "Action approved. Agent resumed."
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/reject/{action_id}")
def reject(action_id: int, request: ReviewRequest):
    try:
        run_id = get_action_run(action_id)

        review_action(
            action_id,
            request.reviewer,
            "REJECTED"
        )

        return resume_agent(run_id, False)

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/runs")
def get_runs():
    result = execute_query(
        """
        SELECT
            run_id,
            state->'messages'->1->>'content' AS goal,
            status,
            CASE
                WHEN state->>'tokens' ~ '^[0-9]+$'
                THEN (state->>'tokens')::integer
                ELSE 0
            END AS total_tokens,
            created_at
        FROM agent_runs
        ORDER BY created_at DESC
        """
    )

    return [dict(row) for row in result]


@app.get("/runs/{run_id}")
def get_run(run_id: str):
    result = execute_query(
        """
        SELECT run_id, status, created_at, state
        FROM agent_runs
        WHERE run_id = %s
        """,
        (run_id,)
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Run not found"
        )

    run = dict(result[0])
    state = run.get("state") or {}

    if isinstance(state, str):
        state = json.loads(state)

    return {
        "run": {
            "run_id": run["run_id"],
            "status": run["status"],
            "created_at": run["created_at"]
        },
        "steps": get_run_steps(run_id),
        "pending_action_id": state.get("pending_action_id"),
        "pending_tool": state.get("pending_tool"),
        "answer": state.get("final_answer"),
        "tokens": state.get("tokens", 0)
    }
