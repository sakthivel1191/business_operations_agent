# Business Operations AI Agent
## Project Overview
The Business Operations AI Agent automates business operations using Python, FastAPI and PostgreSQL.
## Features
- Six business operation tools
- PostgreSQL sales database
- Company knowledge base search
- Mock email drafting
- Mock CRM updates
- Business report generation
- Live exchange rate API
- Input and output guardrails
- Human-in-the-loop approval workflow
- Resumable agent execution
- PostgreSQL audit trail
- Run history APIs
- Unit testing
- Parallel READ tool execution
## Technologies
- Python
- FastAPI
- PostgreSQL
- Pydantic
- OpenRouter
- Pytest
- Requests
## Installation
bash
python -m venv venv
venv\Scripts\activate
## Run Application
bash
uvicorn app.main:app --reload
## Swagger Documentation
http://127.0.0.1:8000/docs
## Run Tests
bash
pytest tests -v
## Approval Workflow
Email and CRM actions require human approval before mock execution.
## Database
PostgreSQL stores sales records, agent runs, pending actions, agent steps, approval logs and guard decisions.
## Project Status
Business Operations AI Agent – Week 8 Day 4 Capstone.
