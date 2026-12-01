from typing import List, Optional
from app.config import settings

try:
    from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
    HAS_NVIDIA_EMBED = True
except ImportError:
    HAS_NVIDIA_EMBED = False

class EmbeddingService:
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self._embedder = None

    def _get_embedder(self):
        if self._embedder is None and HAS_NVIDIA_EMBED and settings.NVIDIA_API_KEY:
            try:
                self._embedder = NVIDIAEmbeddings(
                    model=self.model_name,
                    api_key=settings.NVIDIA_API_KEY,
                    base_url=settings.BASE_URL
                )
            except Exception:
                self._embedder = None
        return self._embedder

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embedder = self._get_embedder()
        if embedder:
            try:
                return embedder.embed_documents(texts)
            except Exception:
                pass

        # Deterministic lightweight fallback vectors for offline or sandbox mode
        vectors = []
        for text in texts:
            vec = [0.0] * 64
            for i, char in enumerate(text[:64]):
                vec[i] = float(ord(char) % 100) / 100.0
            vectors.append(vec)
        return vectors

    def embed_query(self, text: str) -> List[float]:
        embedder = self._get_embedder()
        if embedder:
            try:
                return embedder.embed_query(text)
            except Exception:
                pass
        return self.embed_documents([text])[0]

embedding_service = EmbeddingService()
