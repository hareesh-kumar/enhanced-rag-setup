"""
ChromaDB client for vector storage.
Provides persistent storage for code chunks and their embeddings.
"""

import time
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Tuple
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import numpy as np

from ..core.logger import create_rag_logger
from ..core.config import ChromaDBConfig
from ..metadata.models import EnhancedChunkMetadata


class ChromaDBClient:
    """Client for ChromaDB vector storage."""
    
    def __init__(self, config: ChromaDBConfig):
        """
        Initialize ChromaDB client.
        
        Args:
            config: ChromaDB configuration
        """
        self.config = config
        self.logger = create_rag_logger(__name__)
        
        # Ensure persistence directory exists
        persist_dir = Path(config.persist_directory)
        persist_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize client
        try:
            self.client = chromadb.PersistentClient(
                path=str(persist_dir),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            self.logger.info(f"Initialized ChromaDB client at {persist_dir}")
        except Exception as e:
            self.logger.error(f"Failed to initialize ChromaDB client: {e}")
            raise
        
        # Get or create collection
        self.collection = self._get_or_create_collection()
        self.logger.info(f"Using collection: {self.collection.name}")
    
    def _get_or_create_collection(self):
        """Get existing collection or create new one."""
        try:
            # Try to get existing collection
            collection = self.client.get_collection(
                name=self.config.collection_name,
                embedding_function=embedding_functions.DefaultEmbeddingFunction()
            )
            self.logger.info(f"Found existing collection: {collection.name}")
            return collection
        except Exception:
            # Create new collection
            try:
                collection = self.client.create_collection(
                    name=self.config.collection_name,
                    embedding_function=embedding_functions.DefaultEmbeddingFunction(),
                    metadata={
                        "description": "Code chunks with embeddings",
                        "created_at": time.time(),
                        "distance_metric": self.config.distance_metric
                    }
                )
                self.logger.info(f"Created new collection: {collection.name}")
                return collection
            except Exception as e:
                self.logger.error(f"Failed to create collection: {e}")
                raise
    
    def store_chunks(self, chunks: List[Dict[str, Any]]) -> bool:
        """
        Store code chunks with their embeddings.
        
        Args:
            chunks: List of chunks with content, metadata, and embeddings
            
        Returns:
            True if successful, False otherwise
        """
        if not chunks:
            self.logger.warning("No chunks to store")
            return True
        
        start_time = time.time()
        self.logger.log_processing_start("storing chunks", chunks_count=len(chunks))
        
        try:
            # Prepare data for ChromaDB
            ids = []
            embeddings = []
            documents = []
            metadatas = []
            
            for i, chunk in enumerate(chunks):
                # Generate unique ID
                chunk_id = f"{chunk['metadata'].file_path}_{chunk['metadata'].chunk_index}_{i}"
                ids.append(chunk_id)
                
                # Get embedding
                embedding = chunk.get('embedding')
                if not embedding:
                    self.logger.warning(f"Chunk {chunk_id} has no embedding, skipping")
                    continue
                
                embeddings.append(embedding)
                documents.append(chunk['content'])
                
                # Prepare metadata
                metadata = self._prepare_metadata(chunk['metadata'])
                metadatas.append(metadata)
            
            if not embeddings:
                self.logger.error("No valid embeddings found in chunks")
                return False
            
            # Store in ChromaDB
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            
            duration = time.time() - start_time
            self.logger.log_vector_stored(self.collection.name, len(embeddings), duration=duration)
            
            return True
            
        except Exception as e:
            self.logger.log_error_with_context(e, {"chunks_count": len(chunks)})
            return False
    
    def _prepare_metadata(self, metadata: EnhancedChunkMetadata) -> Dict[str, Any]:
        """Prepare metadata for ChromaDB storage."""
        # Convert metadata to flat dictionary for ChromaDB
        flat_metadata = {
            'file_path': metadata.file_path,
            'language': metadata.language,
            'chunk_index': metadata.chunk_index,
            'chunk_type': metadata.chunk_type.value,
            'start_line': metadata.position.start_line,
            'end_line': metadata.position.end_line,
            'start_char': metadata.position.start_char,
            'end_char': metadata.position.end_char,
            'complexity_score': metadata.complexity_score,
            'semantic_density': metadata.semantic_density,
            'dependency_count': metadata.dependency_count,
            'chunk_size_tokens': metadata.chunk_size_tokens,
            'chunk_size_chars': metadata.chunk_size_chars,
            'created_at': metadata.created_at.isoformat(),
            'updated_at': metadata.updated_at.isoformat()
        }
        
        # Add function signatures as searchable text
        if metadata.function_signatures:
            function_names = [fs.name for fs in metadata.function_signatures]
            flat_metadata['function_names'] = '|'.join(function_names)
        
        # Add class names as searchable text
        if metadata.class_names:
            flat_metadata['class_names'] = '|'.join(metadata.class_names)
        
        # Add import statements as searchable text
        if metadata.import_statements:
            import_modules = [imp.module for imp in metadata.import_statements]
            flat_metadata['import_modules'] = '|'.join(import_modules)
        
        # Add framework patterns
        if metadata.framework_patterns:
            flat_metadata['framework_patterns'] = '|'.join([fp.value for fp in metadata.framework_patterns])
        
        # Add design patterns
        if metadata.design_patterns:
            flat_metadata['design_patterns'] = '|'.join([dp.value for dp in metadata.design_patterns])
        
        # Store full metadata as JSON for detailed retrieval
        flat_metadata['full_metadata'] = json.dumps(metadata.to_dict())
        
        return flat_metadata
    
    def search_similar(self, query_embedding: List[float], 
                      top_k: Optional[int] = None,
                      where: Optional[Dict[str, Any]] = None,
                      where_document: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            where: Metadata filters
            where_document: Document content filters
            
        Returns:
            List of search results with metadata
        """
        top_k = top_k or self.config.top_k
        
        try:
            # Perform search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where,
                where_document=where_document,
                include=['metadatas', 'documents', 'distances']
            )
            
            # Process results
            processed_results = []
            if results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    result = {
                        'id': results['ids'][0][i],
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i],
                        'similarity': 1.0 - results['distances'][0][i]  # Convert distance to similarity
                    }
                    processed_results.append(result)
            
            self.logger.log_query_executed("similarity search", len(processed_results))
            return processed_results
            
        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            return []
    
    def search_by_text(self, query_text: str,
                      top_k: Optional[int] = None,
                      where: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Search by text query (will be embedded automatically).
        
        Args:
            query_text: Text query
            top_k: Number of results to return
            where: Metadata filters
            
        Returns:
            List of search results
        """
        top_k = top_k or self.config.top_k
        
        try:
            # Perform text search
            results = self.collection.query(
                query_texts=[query_text],
                n_results=top_k,
                where=where,
                include=['metadatas', 'documents', 'distances']
            )
            
            # Process results
            processed_results = []
            if results['ids'] and results['ids'][0]:
                for i in range(len(results['ids'][0])):
                    result = {
                        'id': results['ids'][0][i],
                        'content': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i],
                        'similarity': 1.0 - results['distances'][0][i]
                    }
                    processed_results.append(result)
            
            self.logger.log_query_executed(f"text search: {query_text[:50]}...", len(processed_results))
            return processed_results
            
        except Exception as e:
            self.logger.error(f"Text search failed: {e}")
            return []
    
    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific chunk by ID.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            Chunk data or None if not found
        """
        try:
            results = self.collection.get(
                ids=[chunk_id],
                include=['metadatas', 'documents']
            )
            
            if results['ids'] and results['ids'][0]:
                return {
                    'id': results['ids'][0],
                    'content': results['documents'][0],
                    'metadata': results['metadatas'][0]
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Failed to get chunk {chunk_id}: {e}")
            return None
    
    def update_chunk(self, chunk_id: str, 
                    content: Optional[str] = None,
                    metadata: Optional[Dict[str, Any]] = None,
                    embedding: Optional[List[float]] = None) -> bool:
        """
        Update an existing chunk.
        
        Args:
            chunk_id: Chunk identifier
            content: New content
            metadata: New metadata
            embedding: New embedding
            
        Returns:
            True if successful, False otherwise
        """
        try:
            update_data = {}
            
            if content is not None:
                update_data['documents'] = [content]
            
            if metadata is not None:
                update_data['metadatas'] = [metadata]
            
            if embedding is not None:
                update_data['embeddings'] = [embedding]
            
            if update_data:
                self.collection.update(
                    ids=[chunk_id],
                    **update_data
                )
                self.logger.info(f"Updated chunk {chunk_id}")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to update chunk {chunk_id}: {e}")
            return False
    
    def delete_chunk(self, chunk_id: str) -> bool:
        """
        Delete a chunk by ID.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.collection.delete(ids=[chunk_id])
            self.logger.info(f"Deleted chunk {chunk_id}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to delete chunk {chunk_id}: {e}")
            return False
    
    def delete_chunks_by_file(self, file_path: str) -> int:
        """
        Delete all chunks for a specific file.
        
        Args:
            file_path: File path to delete chunks for
            
        Returns:
            Number of chunks deleted
        """
        try:
            # Get chunks for file
            results = self.collection.get(
                where={"file_path": file_path},
                include=['ids']
            )
            
            if not results['ids']:
                return 0
            
            # Delete chunks
            self.collection.delete(ids=results['ids'])
            deleted_count = len(results['ids'])
            
            self.logger.info(f"Deleted {deleted_count} chunks for file {file_path}")
            return deleted_count
            
        except Exception as e:
            self.logger.error(f"Failed to delete chunks for file {file_path}: {e}")
            return 0
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            count = self.collection.count()
            
            # Get sample metadata to determine structure
            sample_results = self.collection.get(
                limit=1,
                include=['metadatas']
            )
            
            metadata_keys = []
            if sample_results['metadatas']:
                metadata_keys = list(sample_results['metadatas'][0].keys())
            
            return {
                'collection_name': self.collection.name,
                'total_chunks': count,
                'metadata_fields': metadata_keys,
                'persist_directory': self.config.persist_directory,
                'distance_metric': self.config.distance_metric
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get collection stats: {e}")
            return {}
    
    def get_chunks_by_metadata(self, 
                              where: Dict[str, Any],
                              limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get chunks filtered by metadata.
        
        Args:
            where: Metadata filters
            limit: Maximum number of results
            
        Returns:
            List of chunks matching criteria
        """
        try:
            results = self.collection.get(
                where=where,
                limit=limit,
                include=['metadatas', 'documents']
            )
            
            chunks = []
            if results['ids']:
                for i in range(len(results['ids'])):
                    chunk = {
                        'id': results['ids'][i],
                        'content': results['documents'][i],
                        'metadata': results['metadatas'][i]
                    }
                    chunks.append(chunk)
            
            return chunks
            
        except Exception as e:
            self.logger.error(f"Failed to get chunks by metadata: {e}")
            return []
    
    def clear_collection(self) -> bool:
        """
        Clear all chunks from the collection.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.collection.delete(where={})
            self.logger.info("Cleared all chunks from collection")
            return True
        except Exception as e:
            self.logger.error(f"Failed to clear collection: {e}")
            return False
    
    def backup_collection(self, backup_path: str) -> bool:
        """
        Create a backup of the collection.
        
        Args:
            backup_path: Path to backup directory
            
        Returns:
            True if successful, False otherwise
        """
        try:
            backup_dir = Path(backup_path)
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            # Get all chunks
            results = self.collection.get(
                include=['metadatas', 'documents', 'embeddings']
            )
            
            # Save to backup file
            backup_file = backup_dir / f"collection_backup_{int(time.time())}.json"
            
            backup_data = {
                'collection_name': self.collection.name,
                'backup_timestamp': time.time(),
                'chunks': []
            }
            
            if results['ids']:
                for i in range(len(results['ids'])):
                    chunk_data = {
                        'id': results['ids'][i],
                        'content': results['documents'][i],
                        'metadata': results['metadatas'][i],
                        'embedding': results['embeddings'][i] if results['embeddings'] else None
                    }
                    backup_data['chunks'].append(chunk_data)
            
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Created backup at {backup_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create backup: {e}")
            return False
    
    def health_check(self) -> bool:
        """Perform health check on the database."""
        try:
            # Try to get collection count
            count = self.collection.count()
            return True
        except Exception as e:
            self.logger.error(f"Health check failed: {e}")
            return False
