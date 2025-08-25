"""
Enhanced RAG Retriever for Financial Knowledge Base
"""

import json
import numpy as np
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import hashlib

from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import JSONLoader, TextLoader
from langchain.schema import Document

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    
try:
    from sentence_transformers import CrossEncoder
    CROSSENCODER_AVAILABLE = True
except ImportError:
    CROSSENCODER_AVAILABLE = False

from ..utils.logger import get_logger

logger = get_logger(__name__)


class EnhancedRAGRetriever:
    """
    Production-grade RAG system with reranking and caching
    """
    
    def __init__(
        self,
        embedding_model: str = "text-embedding-ada-002",
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        enable_reranking: bool = True,
        cache_enabled: bool = True
    ):
        self.embedding_model = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.enable_reranking = enable_reranking
        self.cache_enabled = cache_enabled
        
        # Initialize components
        self.embeddings = OpenAIEmbeddings(model=embedding_model)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Initialize reranker if enabled
        if enable_reranking:
            if CROSSENCODER_AVAILABLE:
                self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
            else:
                logger.warning("CrossEncoder not available. Reranking will be disabled.")
                self.enable_reranking = False
                self.reranker = None
        
        # Initialize vector store
        self.vector_store = None
        self.document_metadata = {}
        
        # Cache for frequent queries
        self.query_cache = {}
        
        logger.info("Enhanced RAG Retriever initialized")
    
    def load_documents(self, file_paths: List[str]):
        """
        Load and process documents into the knowledge base
        """
        all_documents = []
        
        for file_path in file_paths:
            path = Path(file_path)
            
            if not path.exists():
                logger.warning(f"File not found: {file_path}")
                continue
            
            # Load based on file type
            if path.suffix == '.json':
                documents = self._load_json_documents(path)
            else:
                documents = self._load_text_documents(path)
            
            # Add metadata
            for doc in documents:
                doc.metadata.update({
                    "source": str(path),
                    "file_type": path.suffix,
                    "document_id": self._generate_doc_id(doc.page_content)
                })
            
            all_documents.extend(documents)
        
        # Split documents into chunks
        chunks = self._chunk_documents(all_documents)
        
        # Create or update vector store
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents(chunks, self.embeddings)
        else:
            self.vector_store.add_documents(chunks)
        
        logger.info(f"Loaded {len(all_documents)} documents, created {len(chunks)} chunks")
    
    def _load_json_documents(self, path: Path) -> List[Document]:
        """Load and parse JSON documents"""
        with open(path, 'r') as f:
            data = json.load(f)
        
        documents = []
        
        # Handle different JSON structures
        if isinstance(data, list):
            for item in data:
                content = json.dumps(item, indent=2)
                doc = Document(
                    page_content=content,
                    metadata={"type": "json_item"}
                )
                documents.append(doc)
        elif isinstance(data, dict):
            for key, value in data.items():
                content = f"{key}:\n{json.dumps(value, indent=2)}"
                doc = Document(
                    page_content=content,
                    metadata={"type": "json_section", "section": key}
                )
                documents.append(doc)
        
        return documents
    
    def _load_text_documents(self, path: Path) -> List[Document]:
        """Load text documents"""
        loader = TextLoader(str(path))
        return loader.load()
    
    def _chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into optimal chunks"""
        chunks = []
        
        for doc in documents:
            doc_chunks = self.text_splitter.split_documents([doc])
            
            # Preserve metadata
            for chunk in doc_chunks:
                chunk.metadata.update(doc.metadata)
            
            chunks.extend(doc_chunks)
        
        return chunks
    
    def _generate_doc_id(self, content: str) -> str:
        """Generate unique document ID"""
        return hashlib.md5(content.encode()).hexdigest()[:8]
    
    async def retrieve(
        self,
        query: str,
        k: int = 5,
        score_threshold: float = 0.7
    ) -> List[Dict]:
        """
        Retrieve relevant documents with reranking
        """
        # Check cache
        cache_key = f"{query}_{k}_{score_threshold}"
        if self.cache_enabled and cache_key in self.query_cache:
            logger.debug(f"Cache hit for query: {query[:50]}...")
            return self.query_cache[cache_key]
        
        # Initial retrieval
        initial_results = self.vector_store.similarity_search_with_score(
            query,
            k=k * 3 if self.enable_reranking else k  # Get more for reranking
        )
        
        # Filter by threshold
        filtered_results = [
            (doc, score) for doc, score in initial_results
            if score >= score_threshold
        ]
        
        # Rerank if enabled
        if self.enable_reranking and filtered_results:
            reranked_results = self._rerank_results(query, filtered_results)
            final_results = reranked_results[:k]
        else:
            final_results = filtered_results[:k]
        
        # Format results
        formatted_results = []
        for doc, score in final_results:
            formatted_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": float(score),
                "title": doc.metadata.get("section", "Document"),
                "source": doc.metadata.get("source", "Unknown")
            })
        
        # Cache results
        if self.cache_enabled:
            self.query_cache[cache_key] = formatted_results
        
        return formatted_results
    
    def _rerank_results(
        self,
        query: str,
        results: List[Tuple[Document, float]]
    ) -> List[Tuple[Document, float]]:
        """Rerank results using cross-encoder"""
        if not self.reranker:
            return results
        
        # Prepare pairs for reranking
        pairs = [[query, doc.page_content] for doc, _ in results]
        
        # Get reranking scores
        rerank_scores = self.reranker.predict(pairs)
        
        # Combine with original scores (weighted average)
        combined_results = []
        for i, (doc, orig_score) in enumerate(results):
            combined_score = 0.3 * orig_score + 0.7 * rerank_scores[i]
            combined_results.append((doc, combined_score))
        
        # Sort by combined score
        combined_results.sort(key=lambda x: x[1], reverse=True)
        
        return combined_results