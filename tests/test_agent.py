import pytest
from app.models.schemas import TaskRequest
from app.agent.service import run_business_agent


def test_approved_claim_within_policy():
    req = TaskRequest(
        task="Customer #4928 reports order #1082 was delivered damaged yesterday and requests a refund under VIP policy."
    )
    res = run_business_agent(req)
    
    assert res.status == "COMPLETED"
    assert res.decision == "APPROVED"
    assert res.requires_human_review is False
    assert len(res.actions_taken) == 1
    assert res.actions_taken[0]["action"] == "process_refund"
    assert res.actions_taken[0]["amount_processed"] == 89.50
    assert len(res.policy_citations) > 0
    assert len(res.audit_trail) >= 4


def test_escalated_high_value_claim():
    req = TaskRequest(
        task="Customer #4928 reports order #1083 arrived broken, requesting compensation."
    )
    res = run_business_agent(req)
    
    assert res.status == "REQUIRES_HUMAN_APPROVAL"
    assert res.decision == "ESCALATED"
    assert res.requires_human_review is True
    # Action API must NOT execute autonomously for amounts > $200
    assert len(res.actions_taken) == 0
    assert "exceeds the autonomous threshold of $200.00" in res.resolution_summary


def test_rejected_outside_window():
    req = TaskRequest(
        task="Customer #1002 reports order #2005 is defective and demands a refund."
    )
    res = run_business_agent(req)
    
    assert res.status == "COMPLETED"
    assert res.decision == "REJECTED"
    assert res.requires_human_review is False
    assert len(res.actions_taken) == 0
    assert "exceeding the 14-day policy window" in res.resolution_summary


def test_missing_order_graceful_handling():
    req = TaskRequest(
        task="Customer #1002 has an issue with order #9999999 which was damaged."
    )
    res = run_business_agent(req)
    
    assert res.decision == "REJECTED"
    assert "could not be located" in res.resolution_summary
