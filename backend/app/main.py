from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.database import Base, engine
from app import models  # noqa: F401 - ensures models are registered with Base
from app.routers import games, users

load_dotenv()

app = FastAPI(title="Starter API", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    # Dev convenience only. For real migrations, use Alembic instead
    # (see backend/README.md).
    Base.metadata.create_all(bind=engine)

# Allow the Vite dev server (and any other origins you add) to call this API.
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    message: str


@app.get("/api/health", response_model=Message)
def health_check() -> Message:
    return Message(message="Backend is running")


@app.get("/api/hello", response_model=Message)
def hello(name: str = "World") -> Message:
    return Message(message=f"Hello, {name}!")

app.include_router(games.router)
app.include_router(users.router)