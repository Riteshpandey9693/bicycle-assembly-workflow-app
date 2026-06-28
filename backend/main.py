from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.handlers import register_exception_handlers
from app.core.logger import logger
from app.routes.auth import router as auth_router
from app.routes.bicycle import router as bicycle_router
from app.routes.part import router as part_router
from app.seed import seed_default_user


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_default_user()
    logger.info("Application startup complete")
    yield
    logger.info("Application shutdown")


app = FastAPI(
    title="Bicycle Assembly Workflow API",
    description=(
        "REST API for managing bicycle assembly workflows. "
        "Authenticate with JWT, create bicycles with auto-generated parts, "
        "and track part progress through Procurement, Assembly, and Done stages."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(bicycle_router)
app.include_router(part_router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "Bicycle Workflow API is running"}
