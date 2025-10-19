"""
Startup script to automatically load sample data into the knowledge base
This ensures the chatbot has meaningful data to work with on startup
"""

import asyncio
import logging
from services.data_loader import data_loader

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def load_initial_data():
    """Load initial sample data into the knowledge base"""
    try:
        logger.info("Starting initial data loading...")
        
        # Load all sample documents
        result = await data_loader.load_sample_documents()
        
        if result["success"]:
            logger.info(f"✅ Successfully loaded {result['loaded_count']} documents")
            logger.info(f"📚 Categories: {', '.join(result['categories'])}")
            logger.info(f"🌍 Languages: {', '.join(result['languages'])}")
            logger.info(f"📖 Topics: {', '.join(result['topics'])}")
        else:
            logger.error(f"❌ Failed to load documents: {result['message']}")
            
        return result
        
    except Exception as e:
        logger.error(f"❌ Error during initial data loading: {str(e)}")
        return {"success": False, "message": str(e)}

async def get_knowledge_stats():
    """Get and display knowledge base statistics"""
    try:
        stats = data_loader.get_document_stats()
        logger.info("📊 Knowledge Base Statistics:")
        logger.info(f"   Total documents: {stats['total_documents']}")
        logger.info(f"   Categories: {stats['categories']}")
        logger.info(f"   Languages: {stats['languages']}")
        logger.info(f"   Topics: {stats['topics']}")
        return stats
    except Exception as e:
        logger.error(f"Error getting knowledge stats: {str(e)}")
        return None

if __name__ == "__main__":
    # Run the data loading
    asyncio.run(load_initial_data())
