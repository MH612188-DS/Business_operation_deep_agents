from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """
    Central LangGraph state structure managed across planning, tool execution, and synthesis.
    """
    messages: Annotated[List[BaseMessage], add_messages]
    task: str
    session_id: str
    step_count: int
    extracted_entities: Dict[str, Any]
    db_record: Optional[Dict[str, Any]]
    policy_info: Optional[Dict[str, Any]]
    action_result: Optional[Dict[str, Any]]
    actions_taken: List[Dict[str, Any]]
    audit_trail: List[Dict[str, Any]]
    requires_human_review: bool
    decision: str
    resolution_summary: str
    policy_citations: List[str]
    status: str
    error: Optional[str]
