"""
Data loader service for populating the vector store with sample documents
Handles loading and managing knowledge base documents
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

from services.rag_pipeline import RAGPipeline
from data.sample_documents import get_sample_documents, get_documents_by_category, get_documents_by_language
from utils.config import get_settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataLoader:
    """Service for loading and managing knowledge base documents"""
    
    def __init__(self):
        self.settings = get_settings()
        self.rag_pipeline = RAGPipeline()
        self.loaded_documents_count = 0
    
    async def load_sample_documents(self, force_reload: bool = False) -> Dict[str, Any]:
        """
        Load all sample documents into the vector store
        
        Args:
            force_reload: If True, reload documents even if already loaded
            
        Returns:
            Dict with loading results
        """
        try:
            logger.info("Starting to load sample documents...")
            
            # Get all sample documents
            documents = get_sample_documents()
            
            if not documents:
                logger.warning("No sample documents found")
                return {
                    "success": False,
                    "message": "No sample documents found",
                    "loaded_count": 0
                }
            
            # Prepare documents and metadata
            document_texts = [doc["content"] for doc in documents]
            document_metadata = [doc["metadata"] for doc in documents]
            
            # Add timestamp to metadata
            for metadata in document_metadata:
                metadata["loaded_at"] = datetime.utcnow().isoformat()
                metadata["source_type"] = "sample_data"
            
            # Load documents into vector store
            await self.rag_pipeline.add_documents(document_texts, document_metadata)
            
            self.loaded_documents_count = len(documents)
            
            logger.info(f"Successfully loaded {len(documents)} sample documents")
            
            return {
                "success": True,
                "message": f"Successfully loaded {len(documents)} sample documents",
                "loaded_count": len(documents),
                "categories": list(set(doc["metadata"]["category"] for doc in documents)),
                "languages": list(set(doc["metadata"]["language"] for doc in documents)),
                "topics": list(set(doc["metadata"]["topic"] for doc in documents))
            }
            
        except Exception as e:
            logger.error(f"Error loading sample documents: {str(e)}")
            return {
                "success": False,
                "message": f"Error loading documents: {str(e)}",
                "loaded_count": 0
            }
    
    async def load_documents_by_category(self, category: str) -> Dict[str, Any]:
        """
        Load documents filtered by category
        
        Args:
            category: Category to filter documents by
            
        Returns:
            Dict with loading results
        """
        try:
            documents = get_documents_by_category(category)
            
            if not documents:
                return {
                    "success": False,
                    "message": f"No documents found for category: {category}",
                    "loaded_count": 0
                }
            
            document_texts = [doc["content"] for doc in documents]
            document_metadata = [doc["metadata"] for doc in documents]
            
            # Add timestamp to metadata
            for metadata in document_metadata:
                metadata["loaded_at"] = datetime.utcnow().isoformat()
                metadata["source_type"] = "sample_data"
            
            await self.rag_pipeline.add_documents(document_texts, document_metadata)
            
            logger.info(f"Loaded {len(documents)} documents for category: {category}")
            
            return {
                "success": True,
                "message": f"Loaded {len(documents)} documents for category: {category}",
                "loaded_count": len(documents),
                "category": category
            }
            
        except Exception as e:
            logger.error(f"Error loading documents for category {category}: {str(e)}")
            return {
                "success": False,
                "message": f"Error loading documents: {str(e)}",
                "loaded_count": 0
            }
    
    async def load_documents_by_language(self, language: str) -> Dict[str, Any]:
        """
        Load documents filtered by language
        
        Args:
            language: Language to filter documents by
            
        Returns:
            Dict with loading results
        """
        try:
            documents = get_documents_by_language(language)
            
            if not documents:
                return {
                    "success": False,
                    "message": f"No documents found for language: {language}",
                    "loaded_count": 0
                }
            
            document_texts = [doc["content"] for doc in documents]
            document_metadata = [doc["metadata"] for doc in documents]
            
            # Add timestamp to metadata
            for metadata in document_metadata:
                metadata["loaded_at"] = datetime.utcnow().isoformat()
                metadata["source_type"] = "sample_data"
            
            await self.rag_pipeline.add_documents(document_texts, document_metadata)
            
            logger.info(f"Loaded {len(documents)} documents for language: {language}")
            
            return {
                "success": True,
                "message": f"Loaded {len(documents)} documents for language: {language}",
                "loaded_count": len(documents),
                "language": language
            }
            
        except Exception as e:
            logger.error(f"Error loading documents for language {language}: {str(e)}")
            return {
                "success": False,
                "message": f"Error loading documents: {str(e)}",
                "loaded_count": 0
            }
    
    async def add_custom_documents(
        self, 
        documents: List[str], 
        metadatas: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Add custom documents to the vector store
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dictionaries
            
        Returns:
            Dict with loading results
        """
        try:
            if not documents:
                return {
                    "success": False,
                    "message": "No documents provided",
                    "loaded_count": 0
                }
            
            # Prepare metadata
            if metadatas is None:
                metadatas = []
                for i, doc in enumerate(documents):
                    metadatas.append({
                        "source": f"custom_doc_{i}",
                        "category": "custom",
                        "language": "english",
                        "topic": "custom",
                        "loaded_at": datetime.utcnow().isoformat(),
                        "source_type": "custom_data"
                    })
            else:
                # Add timestamp to existing metadata
                for metadata in metadatas:
                    metadata["loaded_at"] = datetime.utcnow().isoformat()
                    metadata["source_type"] = "custom_data"
            
            await self.rag_pipeline.add_documents(documents, metadatas)
            
            logger.info(f"Added {len(documents)} custom documents")
            
            return {
                "success": True,
                "message": f"Successfully added {len(documents)} custom documents",
                "loaded_count": len(documents)
            }
            
        except Exception as e:
            logger.error(f"Error adding custom documents: {str(e)}")
            return {
                "success": False,
                "message": f"Error adding documents: {str(e)}",
                "loaded_count": 0
            }
    
    def get_available_categories(self) -> List[str]:
        """Get list of available document categories"""
        documents = get_sample_documents()
        return list(set(doc["metadata"]["category"] for doc in documents))
    
    def get_available_languages(self) -> List[str]:
        """Get list of available document languages"""
        documents = get_sample_documents()
        return list(set(doc["metadata"]["language"] for doc in documents))
    
    def get_available_topics(self) -> List[str]:
        """Get list of available document topics"""
        documents = get_sample_documents()
        return list(set(doc["metadata"]["topic"] for doc in documents))
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Get statistics about available documents"""
        documents = get_sample_documents()
        
        categories = {}
        languages = {}
        topics = {}
        
        for doc in documents:
            category = doc["metadata"]["category"]
            language = doc["metadata"]["language"]
            topic = doc["metadata"]["topic"]
            
            categories[category] = categories.get(category, 0) + 1
            languages[language] = languages.get(language, 0) + 1
            topics[topic] = topics.get(topic, 0) + 1
        
        return {
            "total_documents": len(documents),
            "categories": categories,
            "languages": languages,
            "topics": topics,
            "loaded_count": self.loaded_documents_count
        }

# Global data loader instance
data_loader = DataLoader()
