"""
Test script to verify the chatbot improvements
Tests the knowledge base and context management
"""

import asyncio
import requests
import json
from typing import Dict, Any

class ChatbotTester:
    """Test the chatbot functionality"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session_id = None
    
    def test_health(self) -> bool:
        """Test if the API is running"""
        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("✅ API is running")
                return True
            else:
                print(f"❌ API health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Cannot connect to API: {str(e)}")
            return False
    
    def load_sample_data(self) -> bool:
        """Load sample data into the knowledge base"""
        try:
            response = requests.post(f"{self.base_url}/api/knowledge/load-sample")
            if response.status_code == 200:
                result = response.json()
                if result["success"]:
                    print(f"✅ Loaded {result['loaded_count']} documents")
                    print(f"📚 Categories: {', '.join(result['categories'])}")
                    return True
                else:
                    print(f"❌ Failed to load data: {result['message']}")
                    return False
            else:
                print(f"❌ Failed to load data: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            return False
    
    def get_knowledge_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        try:
            response = requests.get(f"{self.base_url}/api/knowledge/stats")
            if response.status_code == 200:
                stats = response.json()
                print("📊 Knowledge Base Stats:")
                print(f"   Total documents: {stats['total_documents']}")
                print(f"   Categories: {stats['categories']}")
                print(f"   Languages: {stats['languages']}")
                return stats
            else:
                print(f"❌ Failed to get stats: {response.status_code}")
                return {}
        except Exception as e:
            print(f"❌ Error getting stats: {str(e)}")
            return {}
    
    def send_message(self, message: str, stream: bool = False) -> str:
        """Send a message to the chatbot"""
        try:
            payload = {
                "message": message,
                "session_id": self.session_id,
                "stream": stream
            }
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                if stream:
                    # Handle streaming response
                    return self._handle_streaming_response(response)
                else:
                    result = response.json()
                    self.session_id = result.get("session_id")
                    return result["message"]
            else:
                print(f"❌ Chat request failed: {response.status_code}")
                return f"Error: {response.status_code}"
                
        except Exception as e:
            print(f"❌ Error sending message: {str(e)}")
            return f"Error: {str(e)}"
    
    def _handle_streaming_response(self, response) -> str:
        """Handle streaming response"""
        try:
            full_response = ""
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        data_str = line_str[6:]  # Remove 'data: ' prefix
                        try:
                            data = json.loads(data_str)
                            if data.get('content'):
                                full_response += data['content']
                            if data.get('done'):
                                self.session_id = data.get('session_id')
                                break
                        except json.JSONDecodeError:
                            continue
            return full_response
        except Exception as e:
            print(f"❌ Error handling streaming response: {str(e)}")
            return f"Error: {str(e)}"
    
    def test_conversation_flow(self):
        """Test conversation flow with context"""
        print("\n🧪 Testing conversation flow...")
        
        # Test 1: Basic AI question
        print("\n1. Testing AI knowledge:")
        response1 = self.send_message("What is artificial intelligence?")
        print(f"User: What is artificial intelligence?")
        print(f"Bot: {response1[:200]}...")
        
        # Test 2: Follow-up question (should maintain context)
        print("\n2. Testing context maintenance:")
        response2 = self.send_message("What are the different types of AI?")
        print(f"User: What are the different types of AI?")
        print(f"Bot: {response2[:200]}...")
        
        # Test 3: Programming question
        print("\n3. Testing programming knowledge:")
        response3 = self.send_message("Tell me about Python programming")
        print(f"User: Tell me about Python programming")
        print(f"Bot: {response3[:200]}...")
        
        # Test 4: Urdu language test
        print("\n4. Testing Urdu language support:")
        response4 = self.send_message("AI ke bare mein batao")
        print(f"User: AI ke bare mein batao")
        print(f"Bot: {response4[:200]}...")
        
        return True
    
    def run_full_test(self):
        """Run complete test suite"""
        print("🚀 Starting Chatbot Test Suite")
        print("=" * 50)
        
        # Test 1: Health check
        if not self.test_health():
            print("❌ Cannot proceed - API is not running")
            return False
        
        # Test 2: Load sample data
        print("\n📚 Loading sample data...")
        if not self.load_sample_data():
            print("❌ Cannot proceed - Failed to load sample data")
            return False
        
        # Test 3: Get knowledge stats
        print("\n📊 Getting knowledge base statistics...")
        self.get_knowledge_stats()
        
        # Test 4: Test conversation flow
        self.test_conversation_flow()
        
        print("\n✅ Test suite completed!")
        return True

def main():
    """Main test function"""
    tester = ChatbotTester()
    tester.run_full_test()

if __name__ == "__main__":
    main()
