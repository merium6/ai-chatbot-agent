"""
Memory management service for Redis
Handles short-term chat memory storage and retrieval
"""

import redis
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from utils.config import get_settings

class MemoryManager:
    """Manages chat memory using Redis"""
    
    def __init__(self):
        self.settings = get_settings()
        self.redis_client = None
        self._initialize_redis()
    
    def _initialize_redis(self):
        """Initialize Redis connection"""
        try:
            self.redis_client = redis.from_url(
                self.settings.redis_url,
                decode_responses=True
            )
            # Test connection
            self.redis_client.ping()
        except Exception as e:
            raise Exception(f"Failed to connect to Redis: {str(e)}")
    
    async def get_chat_history(self, session_id: str) -> List[Dict[str, str]]:
        """Retrieve chat history for a session"""
        try:
            key = f"chat_history:{session_id}"
            history_data = self.redis_client.get(key)
            
            if history_data:
                return json.loads(history_data)
            return []
            
        except Exception as e:
            print(f"Error retrieving chat history: {str(e)}")
            return []
    
    async def save_chat_history(
        self, 
        session_id: str, 
        messages: List[Dict[str, str]]
    ) -> bool:
        """Save chat history for a session"""
        try:
            key = f"chat_history:{session_id}"
            
            # Store with 24-hour expiration
            self.redis_client.setex(
                key,
                timedelta(hours=24),
                json.dumps(messages)
            )
            return True
            
        except Exception as e:
            print(f"Error saving chat history: {str(e)}")
            return False
    
    async def add_message(
        self, 
        session_id: str, 
        role: str, 
        content: str
    ) -> bool:
        """Add a single message to chat history"""
        try:
            # Get existing history
            history = await self.get_chat_history(session_id)
            
            # Add new message
            history.append({
                "role": role,
                "content": content,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Save updated history
            return await self.save_chat_history(session_id, history)
            
        except Exception as e:
            print(f"Error adding message: {str(e)}")
            return False
    
    async def clear_chat_history(self, session_id: str) -> bool:
        """Clear chat history for a session"""
        try:
            key = f"chat_history:{session_id}"
            self.redis_client.delete(key)
            return True
            
        except Exception as e:
            print(f"Error clearing chat history: {str(e)}")
            return False
    
    async def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get session information"""
        try:
            key = f"session_info:{session_id}"
            info_data = self.redis_client.get(key)
            
            if info_data:
                return json.loads(info_data)
            
            # Create new session info
            session_info = {
                "session_id": session_id,
                "created_at": datetime.utcnow().isoformat(),
                "message_count": 0
            }
            
            await self.save_session_info(session_id, session_info)
            return session_info
            
        except Exception as e:
            print(f"Error getting session info: {str(e)}")
            return {"session_id": session_id, "created_at": datetime.utcnow().isoformat(), "message_count": 0}
    
    async def save_session_info(self, session_id: str, info: Dict[str, Any]) -> bool:
        """Save session information"""
        try:
            key = f"session_info:{session_id}"
            self.redis_client.setex(
                key,
                timedelta(hours=24),
                json.dumps(info)
            )
            return True
            
        except Exception as e:
            print(f"Error saving session info: {str(e)}")
            return False
