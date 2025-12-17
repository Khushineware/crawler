from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import crawl, chat
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(
    title="RAG Chatbot API",
    description="URL-based RAG pipeline for creating website chatbots",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(crawl.router)
app.include_router(chat.router)

@app.get("/")
async def root():
    return {
        "message": "RAG Chatbot API",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    openai_key_configured = bool(os.getenv("OPENAI_API_KEY"))
    
    return {
        "status": "healthy",
        "openai_configured": openai_key_configured
    }
