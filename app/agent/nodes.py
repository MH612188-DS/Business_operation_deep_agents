import re
from datetime import datetime
from typing import Dict, Any
from app.models.state import AgentState
from app.tools.db_tool import query_database_record
from app.tools.rag_tool import retrieve_knowledge_policy
from app.tools.action_tool import execute_business_action


def plan_and_route_node(state: AgentState) -> Dict[str, Any]:
    """
    Orchestrator Planning Node:
    Extracts business entities from natural-language task, evaluates state,
    and sets planning flags for the next operational step.
    """
    task = state["task"]
    step = state.get("step_count", 0) + 1
    entities = state.get("extracted_entities", {})

    # Entity extraction: look for order ID and customer ID patterns
    if not entities.get("order_id"):
        order_match = re.search(r"order\s*#?([0-9a-zA-Z_-]+)", task, re.IGNORECASE)
        if order_match:
            entities["order_id"] = order_match.group(1)

    if not entities.get("customer_id"):
        cust_match = re.search(r"customer\s*#?([0-9a-zA-Z_-]+)", task, re.IGNORECASE)
        if cust_match:
            entities["customer_id"] = cust_match.group(1)

    # Detect issue category
    if "damaged" in task.lower() or "broken" in task.lower() or "defective" in task.lower():
        entities["issue_type"] = "DAMAGED_ITEM"
    elif "cancel" in task.lower():
        entities["issue_type"] = "CANCELLATION"
    else:
        entities["issue_type"] = "GENERAL_INQUIRY"

    # Requested resolution
    if "refund" in task.lower():
        entities["requested_action"] = "REFUND"
    elif "replace" in task.lower() or "replacement" in task.lower():
        entities["requested_action"] = "REPLACEMENT"
    else:
        entities["requested_action"] = "INQUIRY"

    return {
        "step_count": step,
        "extracted_entities": entities
    }


def query_database_node(state: AgentState) -> Dict[str, Any]:
    """
    Database Pillar Node:
    Queries structured enterprise database for order & customer records.
    """
    step = state.get("step_count", 1)
    entities = state.get("extracted_entities", {})
    order_id = entities.get("order_id")
    audit = list(state.get("audit_trail", []))

    if not order_id:
        audit.append({
            "step": step,
            "tool": "query_database",
            "input_params": {"entity_id": None},
            "output_summary": "Failed: No order ID detected in task context.",
            "status": "ERROR"
        })
        return {
            "db_record": None,
            "audit_trail": audit,
            "error": "No order_id detected in business request."
        }

    result = query_database_record("order_details", order_id)
    audit.append({
        "step": step,
        "tool": "query_database",
        "input_params": {"entity_type": "order_details", "entity_id": order_id},
        "output_summary": f"Query status: {result['status']}. " + (f"Found order for {result['data']['customer_name']} (Tier: {result['data']['customer_tier']}, Amount: ${result['data']['amount']})" if result['status'] == 'FOUND' else "Not found"),
        "status": "SUCCESS" if result["status"] == "FOUND" else "NOT_FOUND"
    })

    db_data = result.get("data")
    if db_data and not entities.get("customer_id"):
        entities["customer_id"] = db_data.get("customer_id")

    return {
        "db_record": db_data,
        "extracted_entities": entities,
        "audit_trail": audit
    }


def query_knowledge_node(state: AgentState) -> Dict[str, Any]:
    """
    Knowledge Pillar (RAG) Node:
    Searches internal SOPs, return window rules, and policy guidelines.
    """
    step = state.get("step_count", 1)
    entities = state.get("extracted_entities", {})
    db_rec = state.get("db_record", {})
    audit = list(state.get("audit_trail", []))

    tier = db_rec.get("customer_tier", "Standard") if db_rec else "Standard"
    issue = entities.get("issue_type", "DAMAGED_ITEM")

    query = f"{tier} tier policy for {issue} return window and refund authorization limits"
    rag_result = retrieve_knowledge_policy(query=query, top_k=2)

    citations = rag_result.get("citations", [])
    policies = rag_result.get("policies", [])

    audit.append({
        "step": step,
        "tool": "query_knowledge_rag",
        "input_params": {"query": query},
        "output_summary": f"Retrieved {len(policies)} policy clauses. Citations: {', '.join(citations)}",
        "status": "SUCCESS"
    })

    return {
        "policy_info": rag_result,
        "policy_citations": citations,
        "audit_trail": audit
    }


def evaluate_policy_node(state: AgentState) -> Dict[str, Any]:
    """
    Policy Verification Node:
    Compares database facts with RAG policy to determine approval, rejection, or human escalation.
    """
    db_rec = state.get("db_record")
    entities = state.get("extracted_entities", {})
    audit = list(state.get("audit_trail", []))
    step = state.get("step_count", 1)

    if not db_rec:
        return {
            "decision": "REJECTED",
            "requires_human_review": False,
            "status": "COMPLETED",
            "resolution_summary": "Task aborted: Order could not be located in operational database."
        }

    # Evaluate delivery date window
    delivered_str = db_rec.get("delivered_at")
    tier = db_rec.get("customer_tier", "Standard")
    amount = float(db_rec.get("amount", 0.0))

    window_days = 30 if "VIP" in tier else 14
    
    # Calculate days since delivery
    is_within_window = True
    try:
        delivered_date = datetime.strptime(delivered_str, "%Y-%m-%d %H:%M:%S")
        days_since = (datetime.now() - delivered_date).days
        if days_since > window_days:
            is_within_window = False
    except Exception:
        days_since = 0

    # Policy threshold guardrail: Max automated refund is $200.00
    if not is_within_window:
        decision = "REJECTED"
        requires_human = False
        summary = f"Order #{db_rec['order_id']} was delivered {days_since} days ago, exceeding the {window_days}-day policy window for {tier} tier."
    elif amount > 200.00:
        decision = "ESCALATED"
        requires_human = True
        summary = f"Claim for Order #{db_rec['order_id']} is eligible under policy, but the order amount (${amount:.2f}) exceeds the autonomous threshold of $200.00. Escalated for human manager sign-off."
    else:
        decision = "APPROVED"
        requires_human = False
        summary = f"Claim for Order #{db_rec['order_id']} is valid under {tier} policy ({days_since} days since delivery, amount ${amount:.2f} <= $200.00 limit)."

    audit.append({
        "step": step,
        "tool": "policy_evaluator",
        "input_params": {"tier": tier, "days_since_delivery": days_since, "amount": amount},
        "output_summary": f"Decision: {decision}. Requires Human Review: {requires_human}.",
        "status": "SUCCESS"
    })

    return {
        "decision": decision,
        "requires_human_review": requires_human,
        "resolution_summary": summary,
        "audit_trail": audit
    }


def execute_action_node(state: AgentState) -> Dict[str, Any]:
    """
    Actions Pillar Node:
    Executes external API transaction (payment refund, RMA generation, notifications).
    """
    step = state.get("step_count", 1)
    db_rec = state.get("db_record", {})
    order_id = db_rec.get("order_id")
    customer_id = db_rec.get("customer_id")
    amount = float(db_rec.get("amount", 0.0))
    audit = list(state.get("audit_trail", []))
    actions_taken = list(state.get("actions_taken", []))

    action_res = execute_business_action(
        action_type="process_refund",
        order_id=order_id,
        customer_id=customer_id,
        amount=amount,
        reason="Damaged item claim validated under VIP SOP",
        idempotency_key=f"idemp_refund_{order_id}"
    )

    actions_taken.append(action_res)
    audit.append({
        "step": step,
        "tool": "execute_action_api",
        "input_params": {"action_type": "process_refund", "order_id": order_id, "amount": amount},
        "output_summary": f"Executed refund API: {action_res.get('message', 'Complete')} (Tx ID: {action_res.get('transaction_id')})",
        "status": "SUCCESS" if action_res.get("status") == "SUCCESS" else "FAILED"
    })

    return {
        "action_result": action_res,
        "actions_taken": actions_taken,
        "audit_trail": audit
    }


def synthesize_node(state: AgentState) -> Dict[str, Any]:
    """
    Validated Result Synthesizer:
    Produces deterministic, structured Pydantic payload, logs, and business summary.
    """
    decision = state.get("decision", "UNKNOWN")
    db_rec = state.get("db_record")
    action_res = state.get("action_result")
    citations = state.get("policy_citations", [])
    requires_human = state.get("requires_human_review", False)

    if decision == "APPROVED" and action_res:
        status = "COMPLETED"
        summary = (
            f"Successfully processed resolution for Order #{db_rec.get('order_id')}. "
            f"Customer {db_rec.get('customer_name')} ({db_rec.get('customer_tier')}) verified eligible. "
            f"Refund of ${db_rec.get('amount'):.2f} disbursed via payment gateway (Tx ID: {action_res.get('transaction_id')}, "
            f"RMA: {action_res.get('rma_number')}). Confirmation email dispatched."
        )
    elif decision == "ESCALATED":
        status = "REQUIRES_HUMAN_APPROVAL"
        summary = state.get("resolution_summary")
    elif decision == "REJECTED":
        status = "COMPLETED"
        summary = state.get("resolution_summary")
    else:
        status = "FAILED"
        summary = state.get("error", "Execution stopped due to incomplete task context.")

    return {
        "status": status,
        "resolution_summary": summary
    }
