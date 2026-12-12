"""DTOs of POST /api/analyze"""
from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    text: str


class FindingOut(BaseModel):
    signal_id: str
    start: int
    end: int
    excerpt: str


class AnalyzeResponse(BaseModel):
    findings: list[FindingOut]
    signals: list[str]
