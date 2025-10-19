"""
RAG Pipeline service using LangChain
Handles document retrieval and response generation
"""

from langchain_openai import OpenAIEmbeddings, OpenAI
from langchain_pinecone import PineconeVectorStore
from langchain.chains import RetrievalQA
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage
from typing import List, Dict, Any, AsyncGenerator
import pinecone
import asyncio
from utils.config import get_settings

class RAGPipeline:
    """RAG Pipeline for document retrieval and response generation"""
    
    def __init__(self):
        self.settings = get_settings()
        self.embeddings = None
        self.vectorstore = None
        self.llm = None
        self.qa_chain = None
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize LangChain components"""
        try:
            # Initialize OpenAI embeddings
            self.embeddings = OpenAIEmbeddings(
                openai_api_key=self.settings.openai_api_key,
                model="text-embedding-3-large"
            )
            
            # Initialize Pinecone
            pinecone.init(
                api_key=self.settings.pinecone_api_key,
                environment=self.settings.pinecone_environment
            )
            
            # Get or create Pinecone index
            if self.settings.pinecone_index_name not in pinecone.list_indexes():
                pinecone.create_index(
                    name=self.settings.pinecone_index_name,
                    dimension=3072,  # text-embedding-3-large dimension
                    metric="cosine"
                )
            
            # Initialize vector store
            self.vectorstore = PineconeVectorStore.from_existing_index(
                index_name=self.settings.pinecone_index_name,
                embedding=self.embeddings
            )
            
            # Initialize LLM
            self.llm = OpenAI(
                openai_api_key=self.settings.openai_api_key,
                model="gpt-4o",
                temperature=self.settings.temperature,
                max_tokens=self.settings.max_tokens,
                streaming=True
            )
            
            # Initialize memory
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )
            
            # Initialize QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vectorstore.as_retriever(
                    search_type="similarity",
                    search_kwargs={"k": 4}
                ),
                memory=memory,
                return_source_documents=True
            )
            
        except Exception as e:
            raise Exception(f"Failed to initialize RAG pipeline: {str(e)}")
    
    async def generate_response(
        self, 
        query: str, 
        chat_history: List[Dict[str, str]] = None
    ) -> AsyncGenerator[str, None]:
        """Generate streaming response using RAG pipeline"""
        try:
            # Prepare chat history for memory
            if chat_history:
                for message in chat_history:
                    if message["role"] == "user":
                        self.qa_chain.memory.chat_memory.add_user_message(message["content"])
                    elif message["role"] == "assistant":
                        self.qa_chain.memory.chat_memory.add_ai_message(message["content"])
            
            # Generate response
            response = self.qa_chain({"query": query})
            
            # Stream the response
            if isinstance(response, dict) and "result" in response:
                result = response["result"]
                # Split into chunks for streaming effect
                words = result.split()
                for i, word in enumerate(words):
                    yield word + " "
                    if i % 3 == 0:  # Small delay every 3 words
                        await asyncio.sleep(0.05)
            else:
                yield "I couldn't generate a response."
                
        except Exception as e:
            yield f"Error generating response: {str(e)}"
    
    async def add_documents(self, documents: List[str], metadatas: List[Dict] = None):
        """Add documents to the vector store"""
        try:
            if metadatas is None:
                metadatas = [{"source": f"doc_{i}"} for i in range(len(documents))]
            
            # Add documents to vector store
            self.vectorstore.add_texts(
                texts=documents,
                metadatas=metadatas
            )
            
        except Exception as e:
            raise Exception(f"Failed to add documents: {str(e)}")
    
    def get_memory_messages(self) -> List[BaseMessage]:
        """Get current memory messages"""
        return self.qa_chain.memory.chat_memory.messages
