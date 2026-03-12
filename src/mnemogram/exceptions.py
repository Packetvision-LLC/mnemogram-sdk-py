"""Custom exceptions for Mnemogram SDK"""

from typing import Any, Dict, Optional


class MnemogramError(Exception):
    """Base exception for all Mnemogram errors"""

    pass


class AuthenticationError(MnemogramError):
    """Raised when authentication fails"""

    pass


class APIError(MnemogramError):
    """Raised when the API returns an error response"""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response_data: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data or {}


class ValidationError(MnemogramError):
    """Raised when request validation fails"""

    pass


class NotFoundError(APIError):
    """Raised when a resource is not found"""

    pass


class RateLimitError(APIError):
    """Raised when rate limit is exceeded"""

    pass
