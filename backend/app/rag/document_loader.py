from pathlib import Path
from typing import List

class DocumentLoader:
    @staticmethod
    def load_text(file_path: str) -> str:
        p = Path(file_path)
        if not p.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

document_loader = DocumentLoader()

