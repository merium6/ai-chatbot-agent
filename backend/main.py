"""
FastAPI main application for RAG AI Agent
Handles chat endpoints and streaming responses
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uvicorn
import os
from dotenv import load_dotenv

from routes.chat import chat_router
from utils.config import get_settings
from startup_data_loader import load_initial_data

# Load environment variables
load_dotenv()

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
    """Load initial data on startup"""
    try:
        print("🚀 Starting RAG AI Agent...")
        print("📚 Loading knowledge base...")
        
        # Load sample documents
        result = await load_initial_data()
        
        if result["success"]:
            print(f"✅ Knowledge base loaded with {result['loaded_count']} documents")
        else:
            print(f"⚠️  Knowledge base loading failed: {result['message']}")
            print("💡 You can manually load data using the /api/knowledge/load-sample endpoint")
            
    except Exception as e:
        print(f"❌ Startup error: {str(e)}")
        print("💡 The API will still work, but you may need to load data manually")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "RAG AI Agent API is running"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    settings = get_settings()
    return {
        "status": "healthy",
        "ai_provider": settings.ai_provider,
        "groq_configured": bool(settings.groq_api_key),
        "openai_configured": bool(settings.openai_api_key),
        "redis_configured": bool(settings.redis_url)
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
