"""
FastAPI application entrypoint.

Run locally with:  uvicorn app.main:app --reload --port 8000
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load backend/.env (GEMINI_API_KEY, GEMINI_MODEL) before anything reads env vars.
load_dotenv()

from app.api.analytics import router as analytics_router
from app.api.relationships import router as relationships_router
from app.api.qa import router as qa_router
from app.api.reports import router as reports_router
from app.api.timeline import router as timeline_router
from app.api.topics import router as topics_router
from app.api.upload import router as upload_router
from app.db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Chat Analyzer", version="0.1.0", lifespan=lifespan)

# Local-only tool: the frontend runs on localhost:3000, backend on localhost:8000.
# No auth, no external origins — this never leaves your machine.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(upload_router)
app.include_router(analytics_router)
app.include_router(relationships_router)
app.include_router(topics_router)
app.include_router(timeline_router)
app.include_router(reports_router)
app.include_router(qa_router)
