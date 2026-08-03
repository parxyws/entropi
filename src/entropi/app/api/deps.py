import secrets
from typing import Generator
from fastapi import HTTPException, Security, status
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.orm import Session
from entropi.databases.session import SessionLocal
from entropi.app.core.config import configuration

x_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key_header: str | None = Security(x_api_key_header)) -> str:
    """FastAPI dependency to securely check the API Key using constant-time comparison."""
    if not api_key_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key header missing",
        )
    if not secrets.compare_digest(api_key_header, configuration.API_KEY):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate API Key",
        )
    return api_key_header


def initialize_db() -> Generator[Session, None, None]:
    """FastAPI dependency that provides a database session."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

