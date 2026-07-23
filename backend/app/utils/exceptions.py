"""Custom exception classes for structured error handling."""


class AppError(Exception):
    """Base application error."""

    def __init__(self, error: str, detail: str, status_code: int = 400):
        super().__init__(detail)
        self.error = error
        self.detail = detail
        self.status_code = status_code

    def to_dict(self):
        return {"error": self.error, "detail": self.detail}


class CSVValidationError(AppError):
    """Raised when CSV validation fails."""

    def __init__(self, detail: str):
        super().__init__(error="invalid_csv", detail=detail, status_code=422)


class NotFoundError(AppError):
    """Raised when a requested resource is not found."""

    def __init__(self, detail: str = "Resource not found"):
        super().__init__(error="not_found", detail=detail, status_code=404)


class AnalysisError(AppError):
    """Raised when AI analysis fails."""

    def __init__(self, detail: str = "Analysis processing failed"):
        super().__init__(error="analysis_error", detail=detail, status_code=500)
