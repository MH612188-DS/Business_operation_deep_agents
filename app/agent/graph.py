from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.models.state import AgentState
from app.agent.nodes import (
    plan_and_route_node,
    query_database_node,
    query_knowledge_node,
    evaluate_policy_node,
    execute_action_node,
    synthesize_node
)


def route_after_policy(state: AgentState) -> str:
    """
    Conditional routing function:
    Only proceeds to external Action API execution if the policy check evaluated to APPROVED
    and does not require human manager review.
    """
    decision = state.get("decision")
    requires_human = state.get("requires_human_review", False)

    if decision == "APPROVED" and not requires_human:
        return "execute_action"
    return "synthesize"


def build_business_ops_graph():
    """
    Builds and compiles the Business Operations Deep Agent LangGraph state machine.
    """
    builder = StateGraph(AgentState)

    # 1. Register Orchestrator Nodes
    builder.add_node("planner", plan_and_route_node)
    builder.add_node("query_database", query_database_node)
    builder.add_node("query_knowledge", query_knowledge_node)
    builder.add_node("evaluate_policy", evaluate_policy_node)
    builder.add_node("execute_action", execute_action_node)
    builder.add_node("synthesize", synthesize_node)

    # 2. Define Execution Graph Edges
    builder.set_entry_point("planner")
    builder.add_edge("planner", "query_database")
    builder.add_edge("query_database", "query_knowledge")
    builder.add_edge("query_knowledge", "evaluate_policy")

    # 3. Dynamic Policy Guardrail Edge
    builder.add_conditional_edges(
        "evaluate_policy",
        route_after_policy,
        {
            "execute_action": "execute_action",
            "synthesize": "synthesize"
        }
    )

    builder.add_edge("execute_action", "synthesize")
    builder.add_edge("synthesize", END)

    # In-memory checkpointer for session state persistence
    checkpointer = MemorySaver()
    return builder.compile(checkpointer=checkpointer)


# Singleton compiled graph
agent_graph = build_business_ops_graph()
