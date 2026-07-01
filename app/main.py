from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import chat
from app.retriever import load_catalog


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Initializing retriever...")
    load_catalog()
    yield


app = FastAPI(
    title="SHL Assessment Recommendation API",
    version="1.0.0",
    lifespan=lifespan,
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


@app.get("/")
def root():
    return {
        "message": "SHL Assessment Recommendation API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat_api(req: ChatRequest):
    return chat([m.model_dump() for m in req.messages])