import time
import uuid
from typing import Dict, Any
from langchain_core.messages import HumanMessage

from app.models.schemas import TaskRequest, TaskResponse, ToolExecutionTrace
from app.models.state import AgentState
from app.agent.graph import agent_graph


def run_business_agent(request: TaskRequest) -> TaskResponse:
    """
    Executes the Business Operations Deep Agent workflow from a natural language request.
    Handles timing, state initialization, LangGraph execution, and Pydantic response validation.
    """
    start_time = time.time()
    session_id = request.session_id or f"sess_{uuid.uuid4().hex[:8]}"

    # Initial state initialization
    initial_state: AgentState = {
        "messages": [HumanMessage(content=request.task)],
        "task": request.task,
        "session_id": session_id,
        "step_count": 0,
        "extracted_entities": {},
        "db_record": None,
        "policy_info": None,
        "action_result": None,
        "actions_taken": [],
        "audit_trail": [],
        "requires_human_review": False,
        "decision": "PENDING",
        "resolution_summary": "",
        "policy_citations": [],
        "status": "PROCESSING",
        "error": None
    }

    config = {"configurable": {"thread_id": session_id}}

    try:
        final_state = agent_graph.invoke(initial_state, config=config)
    except Exception as e:
        execution_time = time.time() - start_time
        return TaskResponse(
            session_id=session_id,
            status="FAILED",
            decision="ERROR",
            resolution_summary=f"Internal agent execution exception: {str(e)}",
            policy_citations=[],
            actions_taken=[],
            requires_human_review=True,
            audit_trail=[],
            execution_time_seconds=round(execution_time, 3)
        )

    execution_time = time.time() - start_time

    # Map audit trail items to typed Pydantic models
    typed_audit = [
        ToolExecutionTrace(
            step=item.get("step", 0),
            tool=item.get("tool", "unknown"),
            input_params=item.get("input_params", {}),
            output_summary=item.get("output_summary", ""),
            status=item.get("status", "SUCCESS")
        )
        for item in final_state.get("audit_trail", [])
    ]

    return TaskResponse(
        session_id=session_id,
        status=final_state.get("status", "COMPLETED"),
        decision=final_state.get("decision", "APPROVED"),
        resolution_summary=final_state.get("resolution_summary", "Completed successfully."),
        policy_citations=final_state.get("policy_citations", []),
        actions_taken=final_state.get("actions_taken", []),
        requires_human_review=final_state.get("requires_human_review", False),
        audit_trail=typed_audit,
        execution_time_seconds=round(execution_time, 3)
    )
