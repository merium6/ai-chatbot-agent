"""
Simple FastAPI backend for RAG AI Agent (without Pinecone dependencies)
Can be used for testing and development
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import uvicorn
import os
import json
import asyncio
from datetime import datetime
from typing import List, Dict, Any

# Initialize FastAPI app
app = FastAPI(
    title="RAG AI Agent API (Simple)",
    description="Simple version for testing without external dependencies",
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

# In-memory storage for demo
chat_sessions = {}

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "RAG AI Agent API (Simple) is running"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "mode": "simple",
        "message": "Running in simple mode without external dependencies"
    }

@app.post("/api/chat")
async def chat_endpoint(request: dict):
    """Simple chat endpoint with mock responses"""
    try:
        message = request.get("message", "")
        session_id = request.get("session_id", "default")
        stream = request.get("stream", True)
        
        if not message:
            raise HTTPException(status_code=400, detail="Message is required")
        
        # Store message in session
        if session_id not in chat_sessions:
            chat_sessions[session_id] = []
        
        chat_sessions[session_id].append({
            "role": "user",
            "content": message,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        if stream:
            # Return streaming response
            return StreamingResponse(
                stream_mock_response(message, session_id),
                media_type="text/plain"
            )
        else:
            # Return complete response
            response_text = f"I received your message: '{message}'. This is a mock response from the simple backend. To get real AI responses, configure your API keys and use the full backend."
            
            chat_sessions[session_id].append({
                "role": "assistant",
                "content": response_text,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            return {
                "message": response_text,
                "session_id": session_id,
                "timestamp": datetime.utcnow().isoformat()
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

async def stream_mock_response(message: str, session_id: str):
    """Stream a mock response"""
    try:
        response_text = f"I received your message: '{message}'. This is a mock response from the simple backend. To get real AI responses, configure your API keys and use the full backend."
        
        # Split response into words for streaming effect
        words = response_text.split()
        for i, word in enumerate(words):
            chunk_data = {
                "content": word + " ",
                "done": False
            }
            yield f"data: {json.dumps(chunk_data)}\n\n"
            await asyncio.sleep(0.1)  # Small delay for streaming effect
        
        # Store complete response
        chat_sessions[session_id].append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Send completion signal
        completion_data = {
            "content": "",
            "done": True,
            "session_id": session_id
        }
        yield f"data: {json.dumps(completion_data)}\n\n"
        
    except Exception as e:
        error_data = {
            "content": f"Error: {str(e)}",
            "done": True,
            "error": True
        }
        yield f"data: {json.dumps(error_data)}\n\n"

@app.get("/api/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    history = chat_sessions.get(session_id, [])
    return {"session_id": session_id, "history": history}

@app.delete("/api/chat/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session"""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    return {"message": "Chat history cleared successfully"}

@app.get("/api/chat/session/{session_id}")
async def get_session_info(session_id: str):
    """Get session information"""
    history = chat_sessions.get(session_id, [])
    return {
        "session_id": session_id,
        "created_at": datetime.utcnow().isoformat(),
        "message_count": len(history)
    }

if __name__ == "__main__":
    print("🚀 Starting Simple RAG AI Agent Backend...")
    print("📝 Note: This is a simple version for testing without external dependencies")
    print("🔧 To use the full version with AI, configure API keys and use main.py")
    uvicorn.run(
        "simple_backend:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
