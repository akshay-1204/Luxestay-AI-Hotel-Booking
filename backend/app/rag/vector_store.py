from typing import List, Dict, Any

class InMemoryVectorStore:
    def __init__(self):
        self.documents: List[Dict[str, Any]] = []

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]] = None):
        metadatas = metadatas or [{} for _ in texts]
        for t, m in zip(texts, metadatas):
            self.documents.append({"text": t, "metadata": m})

    def similarity_search(self, query: str, k: int = 3) -> List[Dict[str, Any]]:
        query_words = set(query.lower().split())
        scored = []
        for doc in self.documents:
            words = set(doc["text"].lower().split())
            overlap = len(query_words.intersection(words))
            scored.append((overlap, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored[:k]]

vector_store = InMemoryVectorStore()

