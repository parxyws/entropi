from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.response import APIResponse
from app.core.logger import get_logger

logger = get_logger("app.api.exceptions")


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Global handler for HTTPExceptions, formatting them as APIResponse."""
    logger.warning(f"HTTPException [{exc.status_code}] on {request.url.path}: {exc.detail}")
    payload = APIResponse(
        code=exc.status_code,
        status="error",
        message=str(exc.detail),
        data=None,
        errors=None,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=payload.model_dump(),
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Global handler for RequestValidationErrors, formatting them as APIResponse."""
    logger.warning(f"ValidationError on {request.url.path}: {exc.errors()}")
    payload = APIResponse(
        code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        status="error",
        message="Request validation error",
        data=None,
        errors=exc.errors(),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=payload.model_dump(),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global catch-all exception handler."""
    logger.error(f"Unhandled Exception on {request.url.path}: {exc}", exc_info=True)
    payload = APIResponse(
        code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        status="error",
        message="Internal server error",
        data=None,
        errors=str(exc),
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=payload.model_dump(),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register custom exception handlers on the FastAPI application instance."""
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

