"""
FastAPI main application for RAG AI Agent
Handles chat endpoints and streaming responses
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uvicorn
import os

from routes.chat import chat_router

# Initialize FastAPI app
app = FastAPI(
    title="RAG AI Agent API",
    description="Context-aware RAG AI Agent with streaming responses",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router, prefix="/api", tags=["chat"])

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        print("🚀 Starting RAG AI Agent with Groq...")
        print("🤖 Using Groq API for AI responses")
        print("✅ Backend ready!")
            
    except Exception as e:
        print(f"❌ Startup error: {str(e)}")
        print("💡 The API will still work")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "RAG AI Agent API is running"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    groq_key = os.getenv("GROQ_API_KEY", "")
    return {
        "status": "healthy",
        "ai_provider": "groq",
        "groq_configured": bool(groq_key),
        "message": "Using Groq API for AI responses"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
