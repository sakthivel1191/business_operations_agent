
const API_URL = "http://127.0.0.1:8000";

let currentRunId = null;
let polling = false;
let displayedSteps = 0;
let currentActionId = null;

async function runAgent() {
    const goal = document.getElementById("goal").value.trim();

    if (!goal) {
        document.getElementById("status").innerText =
            "Please enter a goal.";
        return;
    }

    document.getElementById("runButton").disabled = true;
    document.getElementById("timeline").innerHTML = "";
    document.getElementById("approval").innerHTML = "";
    document.getElementById("answer").innerText = "";
    document.getElementById("tokens").innerText = "0";
    document.getElementById("cost").innerText = "Not available";

    displayedSteps = 0;
    currentActionId = null;
    currentRunId = null;
    polling = false;

    document.getElementById("status").innerText =
        "Starting agent...";

    try {
        const response = await fetch(`${API_URL}/run`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ goal: goal })
        });

        const data = await response.json();

        if (!response.ok) {
            document.getElementById("status").innerText =
                data.detail || "Request failed.";
            return;
        }

        if (!data.run_id) {
            document.getElementById("status").innerText =
                data.message || "Request blocked.";
            return;
        }

        currentRunId = data.run_id;

        document.getElementById("status").innerText =
            `Run started: ${data.status}`;

        startPolling();

    } catch (error) {
        document.getElementById("status").innerText =
            "Cannot connect to agent server.";
    } finally {
        document.getElementById("runButton").disabled = false;
    }
}

async function loadRun() {
    if (!currentRunId) return;

    const response = await fetch(
        `${API_URL}/runs/${currentRunId}`
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Unable to load run.");
    }

    const steps = data.steps || [];
    const timeline = document.getElementById("timeline");

    for (let i = displayedSteps; i < steps.length; i++) {
        const step = steps[i];

        const card = document.createElement("div");
        card.className = "step";

        const thought = document.createElement("p");
        thought.innerText = `Thought: ${step[2]}`;

        const tool = document.createElement("p");
        tool.innerText = `Tool: ${step[3]}`;

        const input = document.createElement("pre");
        input.innerText =
            `Input: ${JSON.stringify(step[4], null, 2)}`;

        const result = document.createElement("pre");
        result.innerText =
            `Result: ${JSON.stringify(step[5], null, 2)}`;

        const tokens = document.createElement("p");
        tokens.innerText = `Tokens: ${step[6]}`;

        const status = document.createElement("p");
        status.innerText = `Step Status: ${step[7]}`;

        card.append(thought, tool, input, result, tokens, status);
        timeline.appendChild(card);
    }

    displayedSteps = steps.length;

    const runStatus = data.run.status;

    document.getElementById("status").innerText =
        `Run status: ${runStatus}`;

    document.getElementById("tokens").innerText =
        data.tokens ?? 0;

    if (data.answer) {
        document.getElementById("answer").innerText =
            data.answer;
    }

    if (runStatus === "PAUSED" && data.pending_action_id) {
        if (currentActionId !== data.pending_action_id) {
            currentActionId = data.pending_action_id;
            showApproval(currentActionId);
        }
    }

    const completedStatuses = [
        "COMPLETED",
        "REJECTED",
        "FAILED",
        "BLOCKED",
        "TOKEN_LIMIT_REACHED",
        "MAX_ITERATIONS_REACHED"
    ];

    if (completedStatuses.includes(runStatus)) {
        polling = false;
        document.getElementById("approval").innerHTML = "";

        if (!data.answer && runStatus !== "COMPLETED") {
            document.getElementById("answer").innerText =
                `Run finished with status: ${runStatus}`;
        }
    }
}

function startPolling() {
    if (polling) return;

    polling = true;

    async function poll() {
        while (polling) {
            try {
                await loadRun();

                if (!polling) break;

                await new Promise(resolve =>
                    setTimeout(resolve, 2000)
                );

            } catch (error) {
                polling = false;
                document.getElementById("status").innerText =
                    error.message;
            }
        }
    }

    poll();
}

function showApproval(actionId) {
    const approval = document.getElementById("approval");

    approval.innerHTML = `
        <h2>Pending Human Approval</h2>
        <p>Action ID: ${actionId}</p>

        <button class="approve"
            onclick="reviewAction(${actionId}, 'approve')">
            Approve
        </button>

        <button class="reject"
            onclick="reviewAction(${actionId}, 'reject')">
            Reject
        </button>
    `;
}

async function reviewAction(actionId, decision) {
    const endpoint =
        decision === "approve" ? "approve" : "reject";

    document.getElementById("status").innerText =
        "Processing approval...";

    try {
        const response = await fetch(
            `${API_URL}/${endpoint}/${actionId}`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    reviewer: "Admin"
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {
            document.getElementById("status").innerText =
                data.detail || "Approval failed.";
            return;
        }

        document.getElementById("approval").innerHTML = "";
        currentActionId = null;

        if (data.answer) {
            document.getElementById("answer").innerText =
                data.answer;
        }

        if (decision === "approve") {
            document.getElementById("status").innerText =
                "Approved. Agent resumed.";
            startPolling();
        } else {
            document.getElementById("status").innerText =
                `Action rejected. Status: ${data.status}`;
            await loadRun();
        }

    } catch (error) {
        document.getElementById("status").innerText =
            "Unable to process approval.";
    }
}
