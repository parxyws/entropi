from fastapi import FastAPI, APIRouter

from entropi.app.api.exceptions import register_exception_handlers
from entropi.app.api.routes import file, research
from entropi.app.core.logger import get_logger

logger = get_logger("app.api")

app = FastAPI(title="Entropi API", version="1.0.0")

api_router = APIRouter()
api_router.include_router(file.router)
api_router.include_router(research.router)

app.include_router(api_router, prefix="/api")

register_exception_handlers(app)

logger.info("API application initialized")
