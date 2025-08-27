"""
Advanced RAG System for Code Analysis

A sophisticated Retrieval-Augmented Generation (RAG) system designed specifically 
for code analysis and understanding using tree-sitter, VoyageAI, and ChromaDB.
"""

__version__ = "1.0.0"
__author__ = "RAG System Team"
__description__ = "Advanced RAG System for Code Analysis"

from .core.rag_engine import RAGEngine
from .core.config import Config
from .core.logger import setup_logging

__all__ = [
    "RAGEngine",
    "Config", 
    "setup_logging"
]
