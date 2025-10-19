"""
FastAPI main application for RAG AI Agent
Handles chat endpoints and streaming responses
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uvicorn
import os

import helpers.date_helper
import helpers.file_helper
import helpers.string_helper
import helpers.validation_helper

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
        
        # Test Groq API connection
        from services.groq_rag_pipeline import GroqRAGPipeline
        try:
            rag_pipeline = GroqRAGPipeline()
            api_status = rag_pipeline.get_api_status()
            
            if api_status["api_key_configured"]:
                print(f"✅ Groq API key configured (length: {api_status['api_key_length']})")
                print(f"🤖 Using model: {api_status['model']}")
                
                # Test actual connection
                connection_ok = await rag_pipeline.test_connection()
                if connection_ok:
                    print("✅ Groq API connection successful")
                else:
                    print("⚠️  Groq API connection test failed - check your API key")
            else:
                print("❌ GROQ_API_KEY not configured - please set it in your .env file")
                print("💡 Copy env.example to .env and add your Groq API key")
                
        except ValueError as e:
            print(f"❌ Configuration error: {str(e)}")
        except Exception as e:
            print(f"⚠️  Could not test Groq API: {str(e)}")
            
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
    try:
        from services.groq_rag_pipeline import GroqRAGPipeline
        rag_pipeline = GroqRAGPipeline()
        api_status = rag_pipeline.get_api_status()
        connection_ok = await rag_pipeline.test_connection()
        
        return {
            "status": "healthy" if connection_ok else "degraded",
            "ai_provider": "groq",
            "groq_configured": api_status["api_key_configured"],
            "api_key_length": api_status["api_key_length"],
            "model": api_status["model"],
            "connection_test": connection_ok,
            "message": "Using Groq API for AI responses" if connection_ok else "Groq API connection issues"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "ai_provider": "groq",
            "error": str(e),
            "message": "Configuration or connection error"
        }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
