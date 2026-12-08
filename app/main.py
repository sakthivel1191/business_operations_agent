
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.agent import execute_agent, resume_agent
from app.approval import review_action
from app.database import execute_query
from app.audit import get_run_steps
from tools.registry import get_tool_list

app = FastAPI(
    title="Business Operations AI Agent",
    description="AI agent for business operations with human approval",
    version="1.0"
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
def run_agent(request: GoalRequest):
    try:
        return execute_agent(request.goal)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

@app.post("/approve/{action_id}")
def approve(action_id: int, request: ReviewRequest):
    try:
        run_id = get_action_run(action_id)

        review_action(
            action_id,
            request.reviewer,
            "APPROVED"
        )

        return resume_agent(run_id, True)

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

def get_action_run(action_id):
    result = execute_query(
        "SELECT run_id FROM pending_actions WHERE id = %s",
        (action_id,)
    )

    if not result:
        raise ValueError("Action not found")

    return result[0]["run_id"]

@app.get("/runs")
def get_runs():
    result = execute_query(
        """
        SELECT run_id, goal, status, total_tokens, created_at
        FROM agent_runs
        ORDER BY created_at DESC
        """
    )

    return [dict(row) for row in result]

@app.get("/runs/{run_id}")
def get_run(run_id: str):
    result = execute_query(
        "SELECT * FROM agent_runs WHERE run_id = %s",
        (run_id,)
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Run not found"
        )

    return {
        "run": dict(result[0]),
        "steps": get_run_steps(run_id)
    }
