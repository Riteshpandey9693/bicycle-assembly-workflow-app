from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router
from app.routes.bicycle import router as bicycle_router
from app.routes.part import router as part_router
from app.seed import seed_default_user

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router, prefix="", tags=["auth"])
app.include_router(bicycle_router)
app.include_router(part_router)


@app.on_event("startup")
def startup() -> None:
    seed_default_user()


@app.get("/")
def root():
    return {"message": "Bicycle Workflow API is running"}
