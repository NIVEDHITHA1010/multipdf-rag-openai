"""
Multi-PDF RAG Service
"""

import time
import logging
from typing import Dict, Any
from llama_index import Document, GPTVectorStoreIndex, ServiceContext
from llama_index.embeddings import OpenAIEmbedding
from llama_index.llm import OpenAI
import PyPDF2

logger = logging.getLogger(__name__)

class MultiPDFRAG:
    """Multi-PDF RAG system"""
    
    def __init__(self):
        """Initialize"""
        try:
            self.embed_model = OpenAIEmbedding()
            self.llm = OpenAI(model="gpt-4")
            self.service_context = ServiceContext.from_defaults(
                embed_model=self.embed_model,
                llm=self.llm
            )
            self.index = GPTVectorStoreIndex([], service_context=self.service_context)
            self.documents = []
            logger.info("MultiPDFRAG initialized")
        except Exception as e:
            logger.error(f"Failed to initialize: {e}")
            raise
    
    def query(self, question: str, top_k: int = 5, include_sources: bool = True) -> Dict[str, Any]:
        """Query PDFs"""
        start_time = time.time()
        
        try:
            query_engine = self.index.as_query_engine(similarity_top_k=top_k)
            response = query_engine.query(question)
            
            latency = (time.time() - start_time) * 1000
            
            sources = []
            if include_sources and hasattr(response, 'source_nodes'):
                sources = [
                    {"content": str(node)[:200], "score": node.score}
                    for node in response.source_nodes[:top_k]
                ]
            
            return {
                "answer": str(response),
                "sources": sources,
                "latency_ms": latency
            }
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
    
    def add_pdf(self, file_path: str) -> Dict[str, Any]:
        """Add PDF to index"""
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    text += page.extract_text()
            
            doc = Document(text=text, metadata={"source": file_path})
            self.documents.append(doc)
            
            self.index = GPTVectorStoreIndex.from_documents(
                self.documents,
                service_context=self.service_context
            )
            
            logger.info(f"Added PDF: {file_path}")
            return {"status": "success", "file": file_path}
        except Exception as e:
            logger.error(f"Add PDF failed: {e}")
            raise
