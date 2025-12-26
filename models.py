from pydantic import BaseModel
from typing import List, Optional

# Model untuk input pertanyaan user pada endpoint /ask


class QuestionRequest(BaseModel):
    question: str

# Model untuk input dokumen baru pada endpoint /add


class DocumentRequest(BaseModel):
    text: str

# Model untuk output jawaban RAG agar struktur JSON konsisten


class RagResponse(BaseModel):
    question: str
    answer: str
    context_used: List[str]
    latency_sec: float
