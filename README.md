# Business Operations Deep Agent

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/Orchestrator-LangGraph-orange.svg)](https://github.com/langchain-ai/langgraph)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-teal.svg)](https://fastapi.tiangolo.com/)
[![Tests](https://img.shields.io/badge/Tests-Passing%20(9%2F9)-brightgreen.svg)]()

An end-to-end autonomous **Business Operations Deep Agent** designed to handle complex natural-language operational tasks. The agent orchestrates dynamic planning, database records lookup, enterprise policy RAG retrieval, and external API action execution with strict safety guardrails and validated structured outputs.

---

## 🏛 Architecture Diagram

```mermaid
flowchart TD
    User([User / System]):::actor -->|Natural Language Business Request| API[FastAPI Gateway Layer]:::layer
    
    subgraph Orchestrator["Agent Orchestrator (LangGraph StateGraph)"]
        State[(State Manager & Memory)]
        Planner[Planner & Intent Classifier]
        Router{Tool & Policy Router}
        Evaluator[Safety & Policy Guardrails]
    end

    API --> Planner
    Planner <--> State
    Planner --> Router

    subgraph Operations["Operational Pillars"]
        DB[(Database Engine\nSQLite / Postgres)]
        RAG[(Knowledge Base\nPolicy & SOP RAG)]
        Actions[Action Dispatcher\nPayment / ERP APIs]
    end

    Router -->|1. Query Records| DB
    Router -->|2. RAG Retrieval| RAG
    Router -->|3. API Execution| Actions

    DB -->|Order & Customer Profile| Evaluator
    RAG -->|Applicable SOP Clauses| Evaluator
    Actions -->|Idempotent API Response| Evaluator

    Evaluator --> Synthesizer[Output Synthesizer & Validator]
    Synthesizer -->|Structured Pydantic Model| API
    Synthesizer --> AuditLog[(Audit Trail Logs)]
    API --> Res([Validated Business Result]):::actor

    classDef actor fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#fff
    classDef layer fill:#0f172a,stroke:#64748b,stroke-width:1px,color:#fff
```

---

## 📁 Repository Structure

```
business_agent_architecture/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI application & REST endpoints
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py              # Pydantic v2 validation models
│   │   └── state.py                # LangGraph AgentState TypedDict
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── graph.py                # LangGraph StateGraph & checkpointing
│   │   ├── nodes.py                # Planning, DB, RAG, Action, & Synthesis nodes
│   │   └── service.py              # Agent execution wrapper
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── db_tool.py              # Pillar 1: Database records query
│   │   ├── rag_tool.py             # Pillar 2: SOP / Knowledge retrieval
│   │   └── action_tool.py          # Pillar 3: External API execution
│   ├── database/
│   │   ├── __init__.py
│   │   └── db.py                   # SQLite engine & seeded demo records
│   └── knowledge/
│       ├── __init__.py
│       ├── vector_store.py         # Semantic RAG retrieval engine
│       └── documents/              # Enterprise SOPs and policy rules
│           ├── damaged_goods_policy.md
│           ├── vip_perks_and_tiering.md
│           └── refund_sop.md
├── tests/
│   ├── __init__.py
│   ├── test_agent.py               # Unit & integration tests for agent logic
│   └── test_api.py                 # FastAPI client endpoint tests
├── scripts/
│   ├── demo.py                     # Interactive rich CLI demonstration
│   └── record_demo.py              # Automated paced script for screen recording
├── Dockerfile                      # Production container build
├── docker-compose.yml              # Local multi-service orchestration
├── pytest.ini                      # Pytest configuration
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
└── README.md                       # Documentation & demo script
```

---

## 🚀 Quickstart

### 1. Installation
Clone the repository and install dependencies:
```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Run Test Suite
Verify that all unit tests and API endpoints pass (9/9):
```bash
pytest -v
```

### 3. Run the Interactive CLI Demo
See the agent execute real operational tasks in a colorized terminal:
```bash
python scripts/demo.py
```

### 4. Launch the FastAPI Server
Start the REST API server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Open **[http://localhost:8000/docs](http://localhost:8000/docs)** to inspect and test the interactive Swagger UI.

---

## 🔌 API Reference

### `POST /api/v1/agent/run`
Submit a natural language business task to the Deep Agent.

#### Request Payload:
```json
{
  "task": "Customer #4928 reports order #1082 was delivered damaged yesterday, requests refund under VIP policy.",
  "user_id": "ops_analyst_1",
  "max_steps": 10
}
```

#### Validated Response (`200 OK`):
```json
{
  "task_id": "task_a4b9c1d2",
  "session_id": "sess_f83910c2",
  "status": "COMPLETED",
  "decision": "APPROVED",
  "resolution_summary": "Successfully processed resolution for Order #1082. Customer Sarah Connor (Gold VIP) verified eligible. Refund of $89.50 disbursed via payment gateway (Tx ID: tx_6500b437e8, RMA: RMA-1082-D9A4). Confirmation email dispatched.",
  "policy_citations": [
    "vip_perks_and_tiering.md § 1. Membership Classifications",
    "damaged_goods_policy.md § 2. Eligibility & Reporting Windows"
  ],
  "actions_taken": [
    {
      "status": "SUCCESS",
      "action": "process_refund",
      "transaction_id": "tx_6500b437e8",
      "idempotency_key": "idemp_process_refund_1082",
      "order_id": "1082",
      "amount_processed": 89.50,
      "rma_number": "RMA-1082-D9A4",
      "notification_sent": true
    }
  ],
  "requires_human_review": false,
  "audit_trail": [
    {
      "step": 1,
      "tool": "query_database",
      "input_params": {"entity_type": "order_details", "entity_id": "1082"},
      "output_summary": "Query status: FOUND. Found order for Sarah Connor (Tier: Gold VIP, Amount: $89.5)",
      "status": "SUCCESS"
    },
    {
      "step": 1,
      "tool": "query_knowledge_rag",
      "input_params": {"query": "Gold VIP tier policy for DAMAGED_ITEM return window and refund authorization limits"},
      "output_summary": "Retrieved 2 policy clauses.",
      "status": "SUCCESS"
    },
    {
      "step": 1,
      "tool": "policy_evaluator",
      "input_params": {"tier": "Gold VIP", "days_since_delivery": 1, "amount": 89.5},
      "output_summary": "Decision: APPROVED. Requires Human Review: False.",
      "status": "SUCCESS"
    },
    {
      "step": 1,
      "tool": "execute_action_api",
      "input_params": {"action_type": "process_refund", "order_id": "1082", "amount": 89.5},
      "output_summary": "Executed refund API: Successfully executed process_refund for Order 1082",
      "status": "SUCCESS"
    }
  ],
  "execution_time_seconds": 0.012
}
```

---

## 🛡 Safety Rails & Escalation Matrix

| Condition | Policy Window | Transaction Limit | Outcome | Action API Dispatched |
| :--- | :--- | :--- | :--- | :--- |
| **Gold VIP, Delivered 1 day ago** | 30 Days | $89.50 (<= $200) | **APPROVED** | ✅ Dispatched via Gateway |
| **Gold VIP, High-Value Item** | 30 Days | $249.00 (> $200) | **ESCALATED** | 🛑 Blocked (Human Review Required) |
| **Standard User, Delivered 40 days ago** | 14 Days | $35.00 (<= $200) | **REJECTED** | 🛑 Not Dispatched (Expired Window) |

---

## 🐳 Deployment

### Deploy with Docker
```bash
docker build -t business-ops-agent .
docker run -p 8000:8000 business-ops-agent
```

### Deploy with Docker Compose
```bash
docker compose up -d
```
Check health:
```bash
curl http://localhost:8000/health
```

---

## 🐙 Uploading to GitHub

To push this repository to your GitHub account:

```bash
# 1. Initialize git (if not already done)
git init

# 2. Stage all project files
git add .

# 3. Create initial commit
git commit -m "feat: complete Business Operations Deep Agent with LangGraph, RAG, and FastAPI"

# 4. Link your GitHub remote repository
# Replace <YOUR-GITHUB-USERNAME> and <REPO-NAME> with your actual details:
git remote add origin https://github.com/<YOUR-GITHUB-USERNAME>/Business_operation_deep_agents.git

# 5. Push to GitHub main branch
git branch -M main
git push -u origin main
```

---

## 🎥 Demonstration Video Recording Script (2 Minutes)

Use this storyboard while recording a Loom, OBS, or screen walkthrough:

| Time | Visual on Screen | Spoken Narration |
| :--- | :--- | :--- |
| **0:00 - 0:30** | Swagger UI (`/docs`) or Architecture Diagram in README | *"Welcome. Today we're showcasing an autonomous Business Operations Deep Agent built with LangGraph. Instead of humans juggling ERPs, policy documents, and payment portals, this agent ingests natural-language requests, queries records, retrieves SOP policies via RAG, and safely triggers action APIs."* |
| **0:30 - 1:00** | Run `python scripts/record_demo.py` or execute `/api/v1/agent/run` in Swagger UI | *"Here, customer #4928 reports a damaged order #1082. Watch the LangGraph state machine: First, it queries our database to find Sarah Connor is a Gold VIP. Second, it uses semantic RAG to pull our Damaged Goods SOP. Third, it evaluates the $89.50 order against our $200 limit and autonomously disburses the refund with an RMA number."* |
| **1:00 - 1:30** | Scenario 2 in terminal (Order #1083, $249.00) | *"Next, we test our safety guardrail. When Order #1083 is requested for refund at $249, the agent recognizes it exceeds the autonomous threshold. Rather than executing the payment API, it escalates with `requires_human_review = True`, safeguarding company funds."* |
| **1:30 - 2:00** | Test suite (`pytest -v`) and code structure | *"The entire system is covered with comprehensive unit and API tests, includes idempotent transaction keys to prevent duplicate payouts, and runs in Docker ready for cloud deployment. Thank you!"* |
