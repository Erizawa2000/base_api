from fastapi import FastAPI, APIRouter
from app.core.settings import settings
from app.api.v1.endpoints.health import router as health_router

def create_app() -> FastAPI:
    app = FastAPI(title=settings.PROJECT_NAME)

    api_v1_router = APIRouter(prefix="/api/v1")
    api_v1_router.include_router(health_router, tags=["health"])

    app.include_router(api_v1_router)
    return app

app = create_app()
