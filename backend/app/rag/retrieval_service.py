from typing import List, Dict, Any
from app.rag.vector_store import vector_store

class RetrievalService:
    @staticmethod
    def retrieve_context(query: str, k: int = 3) -> str:
        results = vector_store.similarity_search(query, k=k)
        if not results:
            return ""
        return "\n\n".join([f"- {r['text']}" for r in results])

retrieval_service = RetrievalService()

