"""Pydantic schemas for CSV upload."""

from dataclasses import dataclass
from pydantic import BaseModel


@dataclass
class ParsedComment:
    """Plain data object for a parsed CSV comment. Used as the boundary
    between ingestion (csv_parser) and analysis (analyzer)."""
    username: str
    comment_text: str


class UploadResponse(BaseModel):
    """Response schema for successful CSV upload."""
    post_id: int
    comments_ingested: int
    comments_skipped: int


class ErrorResponse(BaseModel):
    """Standard error response shape."""
    error: str
    detail: str
