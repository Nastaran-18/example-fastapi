"""
FastAPI entry point.

Your original single-file code is preserved in app/main_original_backup.py.
Routes live in app/routers/.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import vote
from . import models  # noqa: F401 — register ORM models with Base.metadata
from .database import Base, engine
from .routers import posts, users, auth
from .config import Settings



app = FastAPI()

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base.metadata.create_all(bind=engine)

app.include_router(posts.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(vote.router)


@app.get("/")
def root():
    return {"message": "Hello World"}


