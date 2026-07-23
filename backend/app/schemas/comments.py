"""Pydantic schemas for comments responses."""

from pydantic import BaseModel
from typing import Optional


class CommentResponse(BaseModel):
    """Single comment with analysis data."""
    id: int
    username: str
    comment: str
    sentiment: Optional[str] = None
    sentiment_confidence: Optional[float] = None
    toxicity_score: Optional[float] = None
    severity: Optional[str] = None
    category: Optional[str] = None
    language: Optional[str] = None


class CommentsListResponse(BaseModel):
    """Paginated list of comments."""
    total: int
    items: list[CommentResponse]
