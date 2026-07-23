"""Pydantic schemas for dashboard response."""

from pydantic import BaseModel
from typing import Optional


class DashboardResponse(BaseModel):
    """Full dashboard statistics."""
    total_comments: int
    positive_pct: float
    negative_pct: float
    neutral_pct: float
    avg_toxicity: float
    most_toxic_comment_id: Optional[int] = None
    most_frequent_category: str
    threat_count: int
    spam_count: int = 0  # Stub, always 0 for now
    bullying_count: int = 0  # Stub, always 0 for now
    summary: str
    # Additional data for charts
    sentiment_distribution: Optional[list[dict]] = None
    category_counts: Optional[list[dict]] = None
    toxicity_histogram: Optional[list[dict]] = None
