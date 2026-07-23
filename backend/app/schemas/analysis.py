"""Pydantic schemas for analysis and status responses."""

from pydantic import BaseModel
from typing import Optional


class AnalysisResponse(BaseModel):
    """Full analysis result for a single comment."""
    id: int
    comment_id: int
    sentiment: Optional[str] = None
    sentiment_confidence: Optional[float] = None
    toxicity_score: Optional[float] = None
    severe_toxicity: Optional[float] = None
    threat: Optional[float] = None
    insult: Optional[float] = None
    obscene: Optional[float] = None
    identity_attack: Optional[float] = None
    category: Optional[str] = None
    severity: Optional[str] = None
    language: Optional[str] = None


class PostStatusResponse(BaseModel):
    """Response for post processing status."""
    post_id: int
    status: str
    analyzed: int
    total: int
