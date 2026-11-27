from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import uuid


class TaskRequest(BaseModel):
    task: str = Field(..., description="Natural-language business task or instruction")
    session_id: Optional[str] = Field(default_factory=lambda: f"sess_{uuid.uuid4().hex[:8]}")
    user_id: Optional[str] = Field(default="sys_ops")
    max_steps: Optional[int] = Field(default=10, ge=1, le=20)


class ToolExecutionTrace(BaseModel):
    step: int
    tool: str
    input_params: Dict[str, Any]
    output_summary: Any
    status: str


class TaskResponse(BaseModel):
    task_id: str = Field(default_factory=lambda: f"task_{uuid.uuid4().hex[:8]}")
    session_id: str
    status: str = Field(..., description="COMPLETED, REQUIRES_HUMAN_APPROVAL, or FAILED")
    decision: str = Field(..., description="APPROVED, REJECTED, or ESCALATED")
    resolution_summary: str
    policy_citations: List[str] = Field(default_factory=list)
    actions_taken: List[Dict[str, Any]] = Field(default_factory=list)
    requires_human_review: bool = False
    audit_trail: List[ToolExecutionTrace] = Field(default_factory=list)
    execution_time_seconds: float = 0.0
