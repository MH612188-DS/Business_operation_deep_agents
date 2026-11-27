from typing import Dict, Any, List
from app.knowledge.vector_store import rag_engine


def retrieve_knowledge_policy(query: str, top_k: int = 2) -> Dict[str, Any]:
    """
    Perform semantic RAG retrieval against enterprise SOP documents, return windows, and policy limits.
    
    Args:
        query: Natural language query (e.g. 'VIP damaged goods return window and refund limit')
        top_k: Number of relevant policy sections to return
    """
    matches = rag_engine.retrieve(query, top_k=top_k)
    
    if not matches:
        return {
            "status": "NO_MATCH",
            "query": query,
            "citations": [],
            "policies": []
        }
        
    citations = [m["source"] for m in matches]
    summaries = [
        {
            "source": m["source"],
            "title": m["title"],
            "section": m["section"],
            "content": m["content"],
            "relevance_score": m["relevance_score"]
        }
        for m in matches
    ]
    
    return {
        "status": "SUCCESS",
        "query": query,
        "citations": citations,
        "policies": summaries
    }
