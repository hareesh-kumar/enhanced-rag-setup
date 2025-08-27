"""
Main RAG Engine for code analysis.
Orchestrates the entire system including file processing, chunking, embedding generation, and storage.
"""

import time
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
from tqdm import tqdm

from .config import Config
from .logger import create_rag_logger, setup_logging
from ..chunking.ast_chunker import ASTChunker
from ..embeddings.voyageai_client import VoyageAIClient
from ..storage.chromadb_client import ChromaDBClient
from ..metadata.models import EnhancedChunkMetadata


class RAGEngine:
    """Main RAG engine for code analysis."""
    
    def __init__(self, config: Config):
        """
        Initialize RAG engine.
        
        Args:
            config: System configuration
        """
        self.config = config
        self.logger = create_rag_logger(__name__)
        
        # Setup logging
        setup_logging(
            log_level=config.logging.level,
            log_file=str(config.get_logs_path() / "rag_system.log"),
            max_file_size_mb=config.logging.max_file_size_mb,
            backup_count=config.logging.backup_count,
            console_output=config.logging.console_logging,
            file_output=config.logging.file_logging
        )
        
        # Initialize components
        self.logger.info("Initializing RAG Engine components...")
        
        # Initialize AST chunker
        self.chunker = ASTChunker(
            max_chunk_size=config.tree_sitter.max_chunk_size,
            min_chunk_size=config.tree_sitter.min_chunk_size
        )
        
        # Initialize VoyageAI client
        if not config.validate_api_key():
            raise ValueError("Invalid VoyageAI API key. Please set a valid API key in config.yaml")
        
        self.embedding_client = VoyageAIClient(config.voyageai)
        
        # Initialize ChromaDB client
        self.storage_client = ChromaDBClient(config.chromadb)
        
        # File processing cache
        self.processed_files: Set[str] = set()
        self.file_hashes: Dict[str, str] = {}
        
        self.logger.info("RAG Engine initialization complete")
    
    def process_codebase(self, source_dir: Optional[str] = None, force: bool = False) -> Dict[str, Any]:
        """
        Process entire codebase.
        
        Args:
            source_dir: Source code directory (uses config default if None)
            force: Force reprocessing of all files
            
        Returns:
            Processing statistics
        """
        source_path = Path(source_dir) if source_dir else self.config.get_source_code_path()
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source directory not found: {source_path}")
        
        self.logger.log_processing_start("codebase processing", 
                                       source_dir=str(source_path), force=force)
        
        start_time = time.time()
        
        try:
            # Get list of files to process
            files_to_process = self._get_files_to_process(source_path, force)
            
            if not files_to_process:
                self.logger.info("No files to process")
                return {"status": "success", "files_processed": 0, "chunks_created": 0}
            
            self.logger.info(f"Found {len(files_to_process)} files to process")
            
            # Process files
            total_chunks = 0
            processed_files = 0
            failed_files = 0
            
            # Use parallel processing if enabled
            if self.config.performance.batch_processing:
                total_chunks, processed_files, failed_files = self._process_files_parallel(files_to_process)
            else:
                total_chunks, processed_files, failed_files = self._process_files_sequential(files_to_process)
            
            duration = time.time() - start_time
            
            # Generate summary
            summary = {
                "status": "success",
                "source_directory": str(source_path),
                "files_processed": processed_files,
                "files_failed": failed_files,
                "total_chunks_created": total_chunks,
                "processing_duration": duration,
                "average_chunks_per_file": total_chunks / processed_files if processed_files > 0 else 0
            }
            
            self.logger.log_processing_complete("codebase processing", duration, **summary)
            
            return summary
            
        except Exception as e:
            duration = time.time() - start_time
            self.logger.log_error_with_context(e, {"source_dir": str(source_path), "force": force})
            return {
                "status": "error",
                "error": str(e),
                "processing_duration": duration
            }
    
    def _get_files_to_process(self, source_path: Path, force: bool) -> List[Path]:
        """Get list of files to process."""
        files_to_process = []
        
        # Get all files recursively
        for file_path in source_path.rglob("*"):
            if file_path.is_file():
                # Check if file should be processed
                if self._should_process_file(file_path):
                    # Check if file needs processing
                    if force or self._file_needs_processing(file_path):
                        files_to_process.append(file_path)
        
        return files_to_process
    
    def _should_process_file(self, file_path: Path) -> bool:
        """Check if file should be processed based on configuration."""
        # Check file extension
        if file_path.suffix.lower() in self.config.processing.file_extensions:
            return True
        
        # Check for specific filenames (like Dockerfile)
        if file_path.name in self.config.processing.file_extensions:
            return True
        
        # Check exclude patterns
        file_str = str(file_path)
        for pattern in self.config.processing.exclude_patterns:
            if pattern in file_str:
                return False
        
        return False
    
    def _file_needs_processing(self, file_path: Path) -> bool:
        """Check if file needs processing (has changed)."""
        try:
            # Calculate file hash
            current_hash = self._calculate_file_hash(file_path)
            
            # Check if file was processed before
            if str(file_path) in self.file_hashes:
                if self.file_hashes[str(file_path)] == current_hash:
                    return False  # File hasn't changed
            
            # Update hash
            self.file_hashes[str(file_path)] = current_hash
            return True
            
        except Exception as e:
            self.logger.warning(f"Could not check file hash for {file_path}: {e}")
            return True  # Process file if we can't determine hash
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of file content."""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                return hashlib.sha256(content).hexdigest()
        except Exception as e:
            self.logger.warning(f"Could not calculate hash for {file_path}: {e}")
            return str(file_path.stat().st_mtime)  # Fallback to modification time
    
    def _process_files_parallel(self, files: List[Path]) -> tuple:
        """Process files in parallel."""
        total_chunks = 0
        processed_files = 0
        failed_files = 0
        
        max_workers = self.config.processing.max_workers
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all files for processing
            future_to_file = {
                executor.submit(self._process_single_file, file_path): file_path
                for file_path in files
            }
            
            # Process completed futures
            for future in tqdm(as_completed(future_to_file), total=len(files), desc="Processing files"):
                file_path = future_to_file[future]
                try:
                    chunks = future.result()
                    if chunks:
                        total_chunks += len(chunks)
                        processed_files += 1
                        
                        # Store chunks
                        self._store_chunks(chunks)
                    else:
                        failed_files += 1
                        
                except Exception as e:
                    self.logger.error(f"Failed to process {file_path}: {e}")
                    failed_files += 1
        
        return total_chunks, processed_files, failed_files
    
    def _process_files_sequential(self, files: List[Path]) -> tuple:
        """Process files sequentially."""
        total_chunks = 0
        processed_files = 0
        failed_files = 0
        
        for file_path in tqdm(files, desc="Processing files"):
            try:
                chunks = self._process_single_file(file_path)
                if chunks:
                    total_chunks += len(chunks)
                    processed_files += 1
                    
                    # Store chunks
                    self._store_chunks(chunks)
                else:
                    failed_files += 1
                    
            except Exception as e:
                self.logger.error(f"Failed to process {file_path}: {e}")
                failed_files += 1
        
        return total_chunks, processed_files, failed_files
    
    def _process_single_file(self, file_path: Path) -> Optional[List[Dict[str, Any]]]:
        """Process a single file."""
        try:
            # Check file size
            file_size_mb = file_path.stat().st_size / (1024 * 1024)
            if file_size_mb > self.config.processing.max_file_size_mb:
                self.logger.warning(f"File {file_path} is too large ({file_size_mb:.2f}MB), skipping")
                return None
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Determine language
            language = self._detect_language(file_path)
            
            # Chunk the code
            chunks = self.chunker.chunk_code(content, str(file_path), language)
            
            # Generate embeddings
            chunks_with_embeddings = self.embedding_client.generate_embeddings_for_chunks(chunks)
            
            self.logger.log_file_processed(str(file_path), len(chunks_with_embeddings))
            
            return chunks_with_embeddings
            
        except Exception as e:
            self.logger.log_error_with_context(e, {"file_path": str(file_path)})
            return None
    
    def _detect_language(self, file_path: Path) -> str:
        """Detect programming language from file extension."""
        extension = file_path.suffix.lower()
        
        # Language mapping
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.jsx': 'javascript',
            '.ts': 'typescript',
            '.tsx': 'typescript',
            '.java': 'java',
            '.cs': 'csharp',
            '.vb': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby',
            '.cpp': 'cpp',
            '.c': 'cpp',
            '.h': 'cpp',
            '.hpp': 'cpp',
            '.aspx': 'aspnet',
            '.ascx': 'aspnet',
            '.master': 'aspnet',
            '.asp': 'classic_asp',
            '.inc': 'classic_asp'
        }
        
        return language_map.get(extension, 'unknown')
    
    def _store_chunks(self, chunks: List[Dict[str, Any]]) -> bool:
        """Store chunks in vector database."""
        try:
            return self.storage_client.store_chunks(chunks)
        except Exception as e:
            self.logger.error(f"Failed to store chunks: {e}")
            return False
    
    def query(self, query_text: str, 
              top_k: Optional[int] = None,
              filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query the RAG system.
        
        Args:
            query_text: Text query
            top_k: Number of results to return
            filters: Metadata filters
            
        Returns:
            List of search results
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_client.generate_embedding_single(query_text)
            
            # Search in vector database
            results = self.storage_client.search_similar(
                query_embedding=query_embedding,
                top_k=top_k,
                where=filters
            )
            
            self.logger.log_query_executed(query_text, len(results))
            return results
            
        except Exception as e:
            self.logger.log_error_with_context(e, {"query": query_text})
            return []
    
    def query_by_text(self, query_text: str,
                      top_k: Optional[int] = None,
                      filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Query by text (uses ChromaDB's built-in embedding).
        
        Args:
            query_text: Text query
            top_k: Number of results to return
            filters: Metadata filters
            
        Returns:
            List of search results
        """
        try:
            results = self.storage_client.search_by_text(
                query_text=query_text,
                top_k=top_k,
                where=filters
            )
            
            self.logger.log_query_executed(query_text, len(results))
            return results
            
        except Exception as e:
            self.logger.log_error_with_context(e, {"query": query_text})
            return []
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get system status and health information."""
        try:
            status = {
                "rag_engine": "healthy",
                "components": {}
            }
            
            # Check AST chunker
            try:
                # Simple health check
                status["components"]["ast_chunker"] = "healthy"
            except Exception as e:
                status["components"]["ast_chunker"] = f"unhealthy: {e}"
                status["rag_engine"] = "degraded"
            
            # Check VoyageAI client
            try:
                if self.embedding_client.health_check():
                    status["components"]["voyageai"] = "healthy"
                else:
                    status["components"]["voyageai"] = "unhealthy"
                    status["rag_engine"] = "degraded"
            except Exception as e:
                status["components"]["voyageai"] = f"unhealthy: {e}"
                status["rag_engine"] = "degraded"
            
            # Check ChromaDB
            try:
                if self.storage_client.health_check():
                    status["components"]["chromadb"] = "healthy"
                else:
                    status["components"]["chromadb"] = "unhealthy"
                    status["rag_engine"] = "degraded"
            except Exception as e:
                status["components"]["chromadb"] = f"unhealthy: {e}"
                status["rag_engine"] = "degraded"
            
            # Get collection statistics
            try:
                stats = self.storage_client.get_collection_stats()
                status["collection_stats"] = stats
            except Exception as e:
                status["collection_stats"] = {"error": str(e)}
            
            # Get model information
            try:
                model_info = self.embedding_client.get_model_info()
                status["model_info"] = model_info
            except Exception as e:
                status["model_info"] = {"error": str(e)}
            
            return status
            
        except Exception as e:
            return {
                "rag_engine": "error",
                "error": str(e)
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get detailed system statistics."""
        try:
            stats = {}
            
            # Collection statistics
            try:
                collection_stats = self.storage_client.get_collection_stats()
                stats["collection"] = collection_stats
            except Exception as e:
                stats["collection"] = {"error": str(e)}
            
            # Model information
            try:
                model_info = self.embedding_client.get_model_info()
                stats["model"] = model_info
            except Exception as e:
                stats["model"] = {"error": str(e)}
            
            # Processing statistics
            stats["processing"] = {
                "processed_files": len(self.processed_files),
                "cached_files": len(self.file_hashes),
                "max_workers": self.config.processing.max_workers,
                "batch_processing": self.config.performance.batch_processing,
                "batch_size": self.config.performance.batch_size
            }
            
            # Configuration summary
            stats["configuration"] = {
                "source_directory": str(self.config.get_source_code_path()),
                "vector_db_directory": str(self.config.get_vector_db_path()),
                "logs_directory": str(self.config.get_logs_path()),
                "max_chunk_size": self.config.tree_sitter.max_chunk_size,
                "min_chunk_size": self.config.tree_sitter.min_chunk_size,
                "chunking_strategy": self.config.chunking.strategy
            }
            
            return stats
            
        except Exception as e:
            return {"error": str(e)}
    
    def cleanup(self) -> bool:
        """Clean up temporary files and caches."""
        try:
            # Clear file caches
            self.processed_files.clear()
            self.file_hashes.clear()
            
            # Clean up temporary directory
            temp_dir = self.config.get_temp_path()
            if temp_dir.exists():
                for temp_file in temp_dir.glob("*"):
                    try:
                        if temp_file.is_file():
                            temp_file.unlink()
                        elif temp_file.is_dir():
                            import shutil
                            shutil.rmtree(temp_file)
                    except Exception as e:
                        self.logger.warning(f"Could not delete temporary file {temp_file}: {e}")
            
            self.logger.info("Cleanup completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Cleanup failed: {e}")
            return False
    
    def backup_database(self, backup_path: Optional[str] = None) -> bool:
        """Create backup of the vector database."""
        try:
            if not backup_path:
                backup_path = str(self.config.get_logs_path() / "backups")
            
            return self.storage_client.backup_collection(backup_path)
            
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return False
    
    def reset_database(self) -> bool:
        """Reset the vector database (clear all data)."""
        try:
            self.logger.warning("Resetting vector database - all data will be lost!")
            
            # Clear collection
            success = self.storage_client.clear_collection()
            
            if success:
                # Clear caches
                self.processed_files.clear()
                self.file_hashes.clear()
                self.logger.info("Database reset completed")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Database reset failed: {e}")
            return False
