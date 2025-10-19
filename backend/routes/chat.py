"""
Chat API routes for the RAG AI Agent
Handles chat endpoints and streaming responses
"""

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import uuid
from datetime import datetime

from services.groq_rag_pipeline import GroqRAGPipeline
from services.memory_manager import MemoryManager
from services.data_loader import data_loader
from utils.config import get_settings

# Initialize router
chat_router = APIRouter()

# Initialize services
rag_pipeline = GroqRAGPipeline()
memory_manager = MemoryManager()

class ChatMessage(BaseModel):
    """Chat message model"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None

class ChatRequest(BaseModel):
    """Chat request model"""
    message: str
    session_id: Optional[str] = None
    stream: bool = True

class ChatResponse(BaseModel):
    """Chat response model"""
    message: str
    session_id: str
    timestamp: str

@chat_router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint with streaming support"""
    try:
        # Generate or use provided session ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # Get chat history
        chat_history = await memory_manager.get_chat_history(session_id)
        
        # Add user message to history
        await memory_manager.add_message(session_id, "user", request.message)
        
        if request.stream:
            # Return streaming response
            return StreamingResponse(
                stream_chat_response(session_id, request.message, chat_history),
                media_type="text/plain"
            )
        else:
            # Return complete response
            response_text = ""
            async for chunk in rag_pipeline.generate_response(request.message, chat_history):
                response_text += chunk
            
            # Save assistant response
            await memory_manager.add_message(session_id, "assistant", response_text)
            
            return ChatResponse(
                message=response_text,
                session_id=session_id,
                timestamp=datetime.utcnow().isoformat()
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

async def stream_chat_response(session_id: str, message: str, chat_history: List[Dict[str, str]]):
    """Stream chat response"""
    try:
        response_text = ""
        
        # Stream response from RAG pipeline
        async for chunk in rag_pipeline.generate_response(message, chat_history):
            if chunk:
                response_text += chunk
                # Send chunk as Server-Sent Events
                yield f"data: {json.dumps({'content': chunk, 'done': False})}\n\n"
        
        # Save complete response to memory
        await memory_manager.add_message(session_id, "assistant", response_text)
        
        # Send completion signal
        yield f"data: {json.dumps({'content': '', 'done': True, 'session_id': session_id})}\n\n"
        
    except Exception as e:
        error_message = f"Error generating response: {str(e)}"
        yield f"data: {json.dumps({'content': error_message, 'done': True, 'error': True})}\n\n"

@chat_router.get("/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    try:
        history = await memory_manager.get_chat_history(session_id)
        return {"session_id": session_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving chat history: {str(e)}")

@chat_router.delete("/chat/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session"""
    try:
        success = await memory_manager.clear_chat_history(session_id)
        if success:
            return {"message": "Chat history cleared successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear chat history")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing chat history: {str(e)}")

@chat_router.post("/chat/documents")
async def add_documents(request: Dict[str, Any]):
    """Add documents to the vector store"""
    try:
        documents = request.get("documents", [])
        metadatas = request.get("metadatas", [])
        
        if not documents:
            raise HTTPException(status_code=400, detail="No documents provided")
        
        await rag_pipeline.add_documents(documents, metadatas)
        
        return {"message": f"Successfully added {len(documents)} documents"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding documents: {str(e)}")

@chat_router.get("/chat/session/{session_id}")
async def get_session_info(session_id: str):
    """Get session information"""
    try:
        info = await memory_manager.get_session_info(session_id)
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving session info: {str(e)}")

# Knowledge Base Management Endpoints

@chat_router.post("/knowledge/load-sample")
async def load_sample_documents():
    """Load sample documents into the knowledge base"""
    try:
        result = await data_loader.load_sample_documents()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading sample documents: {str(e)}")

@chat_router.post("/knowledge/load-category/{category}")
async def load_documents_by_category(category: str):
    """Load documents by category"""
    try:
        result = await data_loader.load_documents_by_category(category)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading documents by category: {str(e)}")

@chat_router.post("/knowledge/load-language/{language}")
async def load_documents_by_language(language: str):
    """Load documents by language"""
    try:
        result = await data_loader.load_documents_by_language(language)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading documents by language: {str(e)}")

@chat_router.post("/knowledge/add-custom")
async def add_custom_documents(request: Dict[str, Any]):
    """Add custom documents to the knowledge base"""
    try:
        documents = request.get("documents", [])
        metadatas = request.get("metadatas", [])
        
        if not documents:
            raise HTTPException(status_code=400, detail="No documents provided")
        
        result = await data_loader.add_custom_documents(documents, metadatas)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding custom documents: {str(e)}")

@chat_router.get("/knowledge/stats")
async def get_knowledge_stats():
    """Get knowledge base statistics"""
    try:
        stats = data_loader.get_document_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving knowledge stats: {str(e)}")

@chat_router.get("/knowledge/categories")
async def get_available_categories():
    """Get available document categories"""
    try:
        categories = data_loader.get_available_categories()
        return {"categories": categories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving categories: {str(e)}")

@chat_router.get("/knowledge/languages")
async def get_available_languages():
    """Get available document languages"""
    try:
        languages = data_loader.get_available_languages()
        return {"languages": languages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving languages: {str(e)}")

@chat_router.get("/knowledge/topics")
async def get_available_topics():
    """Get available document topics"""
    try:
        topics = data_loader.get_available_topics()
        return {"topics": topics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving topics: {str(e)}")
