"""
Configuration management for the RAG system.
Handles loading, validation, and access to configuration parameters.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import yaml
from pydantic import BaseModel, Field, validator


class DirectoryConfig(BaseModel):
    """Directory configuration settings."""
    source_code: str = Field(default="./source_code", description="Source code directory")
    vector_db: str = Field(default="./vector_db", description="Vector database directory")
    logs: str = Field(default="./logs", description="Log files directory")
    temp: str = Field(default="./temp", description="Temporary files directory")

    @validator('*')
    def validate_paths(cls, v):
        """Ensure paths are valid and create directories if they don't exist."""
        path = Path(v)
        path.mkdir(parents=True, exist_ok=True)
        return str(path.absolute())


class VoyageAIConfig(BaseModel):
    """VoyageAI API configuration."""
    api_key: str = Field(..., description="VoyageAI API key")
    model: str = Field(default="voyage-large-2", description="Embedding model to use")
    batch_size: int = Field(default=32, ge=1, le=100, description="Batch size for embeddings")
    max_retries: int = Field(default=3, ge=1, le=10, description="Maximum retries")
    timeout: int = Field(default=30, ge=10, le=300, description="Timeout in seconds")


class ChromaDBConfig(BaseModel):
    """ChromaDB configuration."""
    persist_directory: str = Field(default="./vector_db", description="Persistence directory")
    collection_name: str = Field(default="code_chunks", description="Collection name")
    distance_metric: str = Field(default="cosine", description="Distance metric")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results to return")


class TreeSitterConfig(BaseModel):
    """Tree-sitter configuration."""
    max_chunk_size: int = Field(default=1000, ge=100, le=5000, description="Maximum chunk size in tokens")
    min_chunk_size: int = Field(default=100, ge=50, le=500, description="Minimum chunk size in tokens")
    merge_small_chunks: bool = Field(default=True, description="Whether to merge small chunks")
    supported_languages: List[str] = Field(default_factory=list, description="Supported languages")


class ChunkingConfig(BaseModel):
    """Chunking strategy configuration."""
    strategy: str = Field(default="hybrid", description="Chunking strategy")
    preserve_ast_boundaries: bool = Field(default=True, description="Preserve AST boundaries")
    quality_threshold: float = Field(default=0.7, ge=0.0, le=1.0, description="Quality threshold")
    include_comments: bool = Field(default=True, description="Include comments in chunks")
    include_whitespace: bool = Field(default=False, description="Include whitespace in chunks")


class MetadataConfig(BaseModel):
    """Metadata extraction configuration."""
    extract_functions: bool = Field(default=True, description="Extract function signatures")
    extract_classes: bool = Field(default=True, description="Extract class definitions")
    extract_imports: bool = Field(default=True, description="Extract import statements")
    extract_variables: bool = Field(default=True, description="Extract variable declarations")
    calculate_complexity: bool = Field(default=True, description="Calculate complexity metrics")
    extract_patterns: bool = Field(default=True, description="Extract design patterns")
    extract_security: bool = Field(default=True, description="Extract security concerns")


class ProcessingConfig(BaseModel):
    """Processing configuration."""
    max_workers: int = Field(default=4, ge=1, le=16, description="Number of worker threads")
    max_file_size_mb: int = Field(default=50, ge=1, le=1000, description="Maximum file size in MB")
    file_extensions: List[str] = Field(default_factory=list, description="File extensions to process")
    exclude_patterns: List[str] = Field(default_factory=list, description="Patterns to exclude")


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = Field(default="INFO", description="Log level")
    format: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    max_file_size_mb: int = Field(default=100, ge=10, le=1000, description="Max log file size")
    backup_count: int = Field(default=5, ge=1, le=20, description="Number of backup files")
    console_logging: bool = Field(default=True, description="Enable console logging")
    file_logging: bool = Field(default=True, description="Enable file logging")


class PerformanceConfig(BaseModel):
    """Performance configuration."""
    enable_ast_cache: bool = Field(default=True, description="Enable AST caching")
    ast_cache_size: int = Field(default=1000, ge=100, le=10000, description="AST cache size")
    enable_incremental: bool = Field(default=True, description="Enable incremental indexing")
    memory_limit_mb: int = Field(default=2048, ge=512, le=16384, description="Memory limit in MB")
    batch_processing: bool = Field(default=True, description="Process files in batches")
    batch_size: int = Field(default=100, ge=10, le=1000, description="Batch size")


class QueryConfig(BaseModel):
    """Query configuration."""
    similarity_threshold: float = Field(default=0.7, ge=0.0, le=1.0, description="Similarity threshold")
    max_results: int = Field(default=10, ge=1, le=100, description="Maximum results")
    enable_metadata_filtering: bool = Field(default=True, description="Enable metadata filtering")
    enable_semantic_search: bool = Field(default=True, description="Enable semantic search")
    enable_fuzzy_matching: bool = Field(default=True, description="Enable fuzzy matching")


class Config(BaseModel):
    """Main configuration class."""
    directories: DirectoryConfig = Field(default_factory=DirectoryConfig)
    voyageai: VoyageAIConfig
    chromadb: ChromaDBConfig = Field(default_factory=ChromaDBConfig)
    tree_sitter: TreeSitterConfig = Field(default_factory=TreeSitterConfig)
    chunking: ChunkingConfig = Field(default_factory=ChunkingConfig)
    metadata: MetadataConfig = Field(default_factory=MetadataConfig)
    processing: ProcessingConfig = Field(default_factory=ProcessingConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    query: QueryConfig = Field(default_factory=QueryConfig)

    @classmethod
    def from_file(cls, config_path: str) -> 'Config':
        """Load configuration from YAML file."""
        config_path = Path(config_path)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        
        return cls(**config_data)
    
    @classmethod
    def from_dict(cls, config_data: Dict[str, Any]) -> 'Config':
        """Create configuration from dictionary."""
        return cls(**config_data)
    
    def validate_api_key(self) -> bool:
        """Validate that VoyageAI API key is set."""
        return bool(self.voyageai.api_key and self.voyageai.api_key != "your_voyageai_api_key_here")
    
    def get_source_code_path(self) -> Path:
        """Get source code directory path."""
        return Path(self.directories.source_code)
    
    def get_vector_db_path(self) -> Path:
        """Get vector database directory path."""
        return Path(self.directories.vector_db)
    
    def get_logs_path(self) -> Path:
        """Get logs directory path."""
        return Path(self.directories.logs)
    
    def get_temp_path(self) -> Path:
        """Get temporary files directory path."""
        return Path(self.directories.temp)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return self.dict()
    
    def save_to_file(self, config_path: str) -> None:
        """Save configuration to YAML file."""
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, indent=2)


def load_config(config_path: str) -> Config:
    """Load configuration from file."""
    return Config.from_file(config_path)


def create_default_config() -> Config:
    """Create default configuration."""
    return Config(
        voyageai=VoyageAIConfig(api_key="your_voyageai_api_key_here")
    )
