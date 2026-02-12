"""Custom exceptions for Mnemogram SDK"""


class MnemogramError(Exception):
    """Base exception for all Mnemogram errors"""
    pass


class AuthenticationError(MnemogramError):
    """Raised when authentication fails"""
    pass


class APIError(MnemogramError):
    """Raised when the API returns an error response"""
    
    def __init__(self, message: str, status_code: int = None, response_data: dict = None):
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