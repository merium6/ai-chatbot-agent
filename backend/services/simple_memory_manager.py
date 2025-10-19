"""
Simple memory management service (in-memory)
Handles short-term chat memory storage and retrieval without Redis
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

class SimpleMemoryManager:
    """Manages chat memory using in-memory storage"""
    
    def __init__(self):
        self.chat_histories = {}  # session_id -> List[Dict]
        self.session_infos = {}   # session_id -> Dict
    
    async def get_chat_history(self, session_id: str) -> List[Dict[str, str]]:
        """Retrieve chat history for a session"""
        return self.chat_histories.get(session_id, [])
    
    async def save_chat_history(
        self, 
        session_id: str, 
        messages: List[Dict[str, str]]
    ) -> bool:
        """Save chat history for a session"""
        self.chat_histories[session_id] = messages
        return True
    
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
        if session_id in self.chat_histories:
            del self.chat_histories[session_id]
        return True
    
    async def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get session information"""
        if session_id in self.session_infos:
            return self.session_infos[session_id]
        
        # Create new session info
        session_info = {
            "session_id": session_id,
            "created_at": datetime.utcnow().isoformat(),
            "message_count": len(await self.get_chat_history(session_id))
        }
        
        self.session_infos[session_id] = session_info
        return session_info
    
    async def save_session_info(self, session_id: str, info: Dict[str, Any]) -> bool:
        """Save session information"""
        self.session_infos[session_id] = info
        return True
