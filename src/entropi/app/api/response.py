from typing import Any, Generic, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standardized API response wrapper."""
    code: int = Field(default=200, description="HTTP status code")
    status: str = Field(default="success", description="Status indicator: 'success' or 'error'")
    message: str = Field(..., description="Human-readable message")
    data: Optional[T] = Field(default=None, description="Response payload")
    errors: Optional[Any] = Field(default=None, description="Detailed error information")


def success_response(
    data: T = None,
    message: str = "Success",
    code: int = 200,
) -> APIResponse[T]:
    """Helper to construct a successful API response."""
    return APIResponse(
        code=code,
        status="success",
        message=message,
        data=data,
        errors=None,
    )


def error_response(
    message: str = "Error occurred",
    code: int = 400,
    errors: Any = None,
) -> APIResponse[None]:
    """Helper to construct an error API response."""
    return APIResponse(
        code=code,
        status="error",
        message=message,
        data=None,
        errors=errors,
    )
