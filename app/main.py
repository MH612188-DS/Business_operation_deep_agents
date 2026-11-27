from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any

from app.models.schemas import TaskRequest, TaskResponse
from app.agent.service import run_business_agent
from app.database.db import db_engine
from app.knowledge.vector_store import rag_engine

app = FastAPI(
    title="Business Operations Deep Agent API",
    description="Autonomous Enterprise Operations Agent built with LangGraph, SQLite, RAG, and Action Execution.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["System"])
def root():
    return {
        "name": "Business Operations Deep Agent",
        "version": "1.0.0",
        "status": "ONLINE",
        "architecture": {
            "orchestrator": "LangGraph StateGraph",
            "pillars": ["Database (SQLite)", "Knowledge (TF-IDF Semantic RAG)", "Actions (Idempotent API Dispatcher)"],
            "safety": "Automated threshold guardrails + Pydantic validation"
        },
        "docs_url": "/docs"
    }


@app.get("/health", tags=["System"])
def health_check():
    # Verify DB connectivity
    try:
        with db_engine.get_connection() as conn:
            conn.execute("SELECT 1")
        db_status = "HEALTHY"
    except Exception as e:
        db_status = f"UNHEALTHY: {str(e)}"

    return {
        "status": "UP",
        "database": db_status,
        "knowledge_base_chunks": len(rag_engine.documents),
        "agent_graph": "COMPILED"
    }


@app.post(
    "/api/v1/agent/run",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    tags=["Agent Operations"],
    summary="Execute Natural Language Business Task"
)
def execute_task(request: TaskRequest):
    """
    Submits a business task to the Deep Agent orchestrator.
    The agent dynamically plans, queries the DB, checks internal policy RAG,
    executes necessary transactional APIs, and returns a validated result.
    """
    if not request.task or not request.task.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The 'task' parameter cannot be empty."
        )

    response = run_business_agent(request)
    return response


@app.get("/api/v1/database/orders", tags=["Operational Data"])
def list_sample_orders() -> List[Dict[str, Any]]:
    """List seeded demo orders with customer profiles for testing."""
    with db_engine.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
        SELECT o.order_id, o.customer_id, c.name as customer_name, c.tier as customer_tier,
               o.product_name, o.amount, o.status, o.delivered_at
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        """)
        return [dict(row) for row in cursor.fetchall()]


@app.get("/api/v1/database/transactions", tags=["Audit & Governance"])
def list_transactions() -> List[Dict[str, Any]]:
    """List all executed transactional actions for audit verification."""
    with db_engine.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transactions ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]


@app.get("/api/v1/knowledge/policies", tags=["Knowledge & RAG"])
def query_knowledge(query: str = "VIP return policy") -> Dict[str, Any]:
    """Inspect knowledge base retrieval directly."""
    results = rag_engine.retrieve(query, top_k=3)
    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }
