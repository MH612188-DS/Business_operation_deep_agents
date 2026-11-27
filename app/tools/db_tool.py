from typing import Dict, Any, Optional
from app.database.db import db_engine


def query_database_record(entity_type: str, entity_id: str) -> Dict[str, Any]:
    """
    Query business database records for an order, customer, or order with customer profile.
    
    Args:
        entity_type: One of 'order', 'customer', or 'order_details'
        entity_id: The primary identifier (e.g., '1082' or '4928')
    """
    entity_type = entity_type.lower()
    
    if entity_type in ["order_details", "order"]:
        record = db_engine.get_order_with_customer(entity_id)
        if record:
            return {
                "status": "FOUND",
                "entity_type": "order_details",
                "data": record
            }
        return {"status": "NOT_FOUND", "message": f"Order {entity_id} was not found in records."}
        
    elif entity_type == "customer":
        record = db_engine.get_customer(entity_id)
        if record:
            return {
                "status": "FOUND",
                "entity_type": "customer",
                "data": record
            }
        return {"status": "NOT_FOUND", "message": f"Customer {entity_id} was not found in records."}
        
    else:
        return {"status": "ERROR", "message": f"Unsupported entity_type: '{entity_type}'. Must be 'order' or 'customer'."}
