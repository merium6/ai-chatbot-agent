"""
Simplified RAG Pipeline using Groq API
Handles document retrieval and response generation without external dependencies
"""

import requests
import json
import asyncio
from typing import List, Dict, Any, AsyncGenerator
from utils.config import get_settings

class GroqRAGPipeline:
    """Simplified RAG Pipeline using Groq API"""
    
    def __init__(self):
        # Use direct environment variable instead of settings
        import os
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set. Please set it in your .env file.")
        self.groq_url = "https://api.groq.com/openai/v1/chat/completions"
        self.model = "llama-3.1-8b-instant"  # Fast and free model
        self.chat_history = {}  # In-memory storage for chat history
    
    async def generate_response(
        self, 
        query: str, 
        chat_history: List[Dict[str, str]] = None,
        session_id: str = "default"
    ) -> AsyncGenerator[str, None]:
        """Generate streaming response using Groq API"""
        try:
            # Prepare messages for Groq API
            messages = []
            
            # Add system message
            messages.append({
                "role": "system",
                "content": "You are a helpful AI assistant. Provide clear, accurate, and helpful responses. Keep responses concise but informative."
            })
            
            # Add chat history if available
            if chat_history:
                for message in chat_history[-10:]:  # Last 10 messages
                    messages.append({
                        "role": message["role"],
                        "content": message["content"]
                    })
            
            # Add current query
            messages.append({
                "role": "user",
                "content": query
            })
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1000,
                "stream": True
            }
            
            # Make request to Groq API
            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.groq_url,
                headers=headers,
                json=payload,
                stream=True,
                timeout=30
            )
            
            if response.status_code != 200:
                error_detail = f"Groq API error (Status: {response.status_code})"
                try:
                    error_data = response.json()
                    if 'error' in error_data:
                        error_detail += f": {error_data['error'].get('message', 'Unknown error')}"
                except:
                    pass
                yield f"Error: {error_detail}. Please check your GROQ_API_KEY configuration."
                return
            
            # Stream the response
            full_response = ""
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data = line[6:]  # Remove 'data: ' prefix
                        if data.strip() == '[DONE]':
                            break
                        
                        try:
                            chunk = json.loads(data)
                            if 'choices' in chunk and len(chunk['choices']) > 0:
                                delta = chunk['choices'][0].get('delta', {})
                                content = delta.get('content', '')
                                if content:
                                    full_response += content
                                    yield content
                        except json.JSONDecodeError:
                            continue
            
            # Store the complete response in chat history
            if session_id not in self.chat_history:
                self.chat_history[session_id] = []
            
            # Add user message
            self.chat_history[session_id].append({
                "role": "user",
                "content": query
            })
            
            # Add assistant response
            self.chat_history[session_id].append({
                "role": "assistant",
                "content": full_response
            })
            
        except requests.exceptions.Timeout:
            yield "I'm sorry, the request timed out. Please try again."
        except requests.exceptions.RequestException as e:
            yield f"I'm sorry, there was a connection error: {str(e)}. Please check your internet connection and try again."
        except ValueError as e:
            yield f"Configuration error: {str(e)}"
        except Exception as e:
            yield f"I apologize, but I encountered an error: {str(e)}. Please try again."
    
    def get_chat_history(self, session_id: str = "default") -> List[Dict[str, str]]:
        """Get chat history for a session"""
        return self.chat_history.get(session_id, [])
    
    def clear_chat_history(self, session_id: str = "default"):
        """Clear chat history for a session"""
        if session_id in self.chat_history:
            del self.chat_history[session_id]
    
    async def test_connection(self) -> bool:
        """Test if Groq API is working"""
        try:
            if not self.groq_api_key:
                return False
                
            test_payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": "Hello"}],
                "max_tokens": 10
            }
            
            headers = {
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.groq_url,
                headers=headers,
                json=test_payload,
                timeout=10
            )
            
            return response.status_code == 200
        except Exception as e:
            print(f"Groq API connection test failed: {str(e)}")
            return False
    
    def get_api_status(self) -> dict:
        """Get detailed API status information"""
        return {
            "api_key_configured": bool(self.groq_api_key),
            "api_key_length": len(self.groq_api_key) if self.groq_api_key else 0,
            "model": self.model,
            "url": self.groq_url
        }
