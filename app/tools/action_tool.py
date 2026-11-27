import uuid
from typing import Dict, Any
from app.database.db import db_engine


def execute_business_action(
    action_type: str,
    order_id: str,
    customer_id: str,
    amount: float,
    reason: str,
    idempotency_key: str = None
) -> Dict[str, Any]:
    """
    Execute transactional enterprise action (e.g. dispatching refund, creating RMA, sending customer alert).
    Uses idempotency keys to ensure at-most-once execution.
    """
    if not idempotency_key:
        idempotency_key = f"idemp_{action_type}_{order_id}_{uuid.uuid4().hex[:8]}"

    # Check if order exists
    order = db_engine.get_order(order_id)
    if not order:
        return {
            "status": "FAILED",
            "action": action_type,
            "error": f"Cannot execute action: Order {order_id} not found."
        }

    # Check if transaction with this idempotency key was already recorded
    with db_engine.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transactions WHERE idempotency_key = ?", (idempotency_key,))
        existing = cursor.fetchone()
        if existing:
            rec = dict(existing)
            return {
                "status": "SUCCESS",
                "action": action_type,
                "transaction_id": rec["transaction_id"],
                "idempotency_key": idempotency_key,
                "order_id": order_id,
                "customer_id": customer_id,
                "amount_processed": rec["amount"],
                "gateway_reference": f"stripe_cached_{rec['transaction_id']}",
                "rma_number": f"RMA-{order_id}-EXISTING",
                "notification_sent": True,
                "message": f"Idempotent replay: Action {action_type} for Order {order_id} was previously completed."
            }

    tx_id = f"tx_{uuid.uuid4().hex[:10]}"
    try:
        # Record new transaction to database
        db_engine.record_transaction(
            tx_id=tx_id,
            order_id=order_id,
            customer_id=customer_id,
            tx_type=action_type.upper(),
            amount=amount,
            status="SUCCESS",
            idempotency_key=idempotency_key,
            reason=reason
        )

        # Simulate external API dispatch (Payment Gateway + ERP + Notification)
        api_response = {
            "status": "SUCCESS",
            "action": action_type,
            "transaction_id": tx_id,
            "idempotency_key": idempotency_key,
            "order_id": order_id,
            "customer_id": customer_id,
            "amount_processed": amount,
            "gateway_reference": f"stripe_ch_{uuid.uuid4().hex[:12]}",
            "rma_number": f"RMA-{order_id}-{uuid.uuid4().hex[:4].upper()}",
            "notification_sent": True,
            "message": f"Successfully executed {action_type} for Order {order_id} (Amount: ${amount:.2f})."
        }
        return api_response

    except Exception as e:
        return {
            "status": "FAILED",
            "action": action_type,
            "error": str(e)
        }
