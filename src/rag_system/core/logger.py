"""
Logging configuration and setup for the RAG system.
Provides structured logging with file rotation and console output.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
import structlog
from structlog import configure, get_logger
from structlog.stdlib import LoggerFactory
from structlog.processors import TimeStamper, add_log_level, format_exc_info
from structlog.dev import ConsoleRenderer
from colorama import init, Fore, Style

# Initialize colorama for cross-platform colored output
init(autoreset=True)


class ColoredConsoleRenderer(ConsoleRenderer):
    """Custom console renderer with colors."""
    
    def __call__(self, logger, method_name, event_dict):
        """Render log entry with colors."""
        # Get the original rendered output
        rendered = super().__call__(logger, method_name, event_dict)
        
        # Add colors based on log level
        level = event_dict.get('level', 'info').lower()
        if level == 'error':
            return f"{Fore.RED}{rendered}{Style.RESET_ALL}"
        elif level == 'warning':
            return f"{Fore.YELLOW}{rendered}{Style.RESET_ALL}"
        elif level == 'info':
            return f"{Fore.BLUE}{rendered}{Style.RESET_ALL}"
        elif level == 'debug':
            return f"{Fore.GREEN}{rendered}{Style.RESET_ALL}"
        
        return rendered


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    max_file_size_mb: int = 100,
    backup_count: int = 5,
    console_output: bool = True,
    file_output: bool = True
) -> None:
    """
    Setup structured logging for the RAG system.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
        max_file_size_mb: Maximum log file size in MB
        backup_count: Number of backup files to keep
        console_output: Enable console logging
        file_output: Enable file logging
    """
    # Convert string level to logging constant
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Configure structlog
    processors = [
        add_log_level,
        TimeStamper(fmt="iso"),
        format_exc_info,
    ]
    
    if console_output:
        processors.append(ColoredConsoleRenderer())
    
    configure(
        processors=processors,
        context_class=dict,
        logger_factory=LoggerFactory(),
        wrapper_class=structlog.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Get the root logger
    logger = logging.getLogger()
    logger.setLevel(numeric_level)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(numeric_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler with rotation
    if file_output and log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create rotating file handler
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_file_size_mb * 1024 * 1024,  # Convert MB to bytes
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(numeric_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Set specific logger levels for external libraries
    logging.getLogger("chromadb").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the specified name.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


class RAGLogger:
    """Enhanced logger for RAG system operations."""
    
    def __init__(self, name: str):
        self.logger = get_logger(name)
        self.name = name
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(message, extra=kwargs)
    
    def exception(self, message: str, **kwargs):
        """Log exception with traceback."""
        self.logger.exception(message, extra=kwargs)
    
    def log_processing_start(self, operation: str, **kwargs):
        """Log the start of a processing operation."""
        self.info(f"Starting {operation}", operation=operation, **kwargs)
    
    def log_processing_complete(self, operation: str, duration: float, **kwargs):
        """Log the completion of a processing operation."""
        self.info(
            f"Completed {operation} in {duration:.2f}s",
            operation=operation,
            duration=duration,
            **kwargs
        )
    
    def log_file_processed(self, file_path: str, chunks_count: int, **kwargs):
        """Log file processing completion."""
        self.info(
            f"Processed {file_path} - {chunks_count} chunks created",
            file_path=file_path,
            chunks_count=chunks_count,
            **kwargs
        )
    
    def log_chunk_created(self, chunk_info: dict, **kwargs):
        """Log chunk creation."""
        self.debug(
            f"Created chunk: {chunk_info.get('chunk_type', 'unknown')}",
            chunk_info=chunk_info,
            **kwargs
        )
    
    def log_embedding_generated(self, batch_size: int, **kwargs):
        """Log embedding generation."""
        self.info(
            f"Generated embeddings for {batch_size} chunks",
            batch_size=batch_size,
            **kwargs
        )
    
    def log_vector_stored(self, collection_name: str, count: int, **kwargs):
        """Log vector storage operation."""
        self.info(
            f"Stored {count} vectors in collection {collection_name}",
            collection_name=collection_name,
            count=count,
            **kwargs
        )
    
    def log_query_executed(self, query: str, results_count: int, **kwargs):
        """Log query execution."""
        self.info(
            f"Executed query: {query[:100]}... - {results_count} results",
            query=query,
            results_count=results_count,
            **kwargs
        )
    
    def log_error_with_context(self, error: Exception, context: dict, **kwargs):
        """Log error with additional context."""
        self.error(
            f"Error occurred: {str(error)}",
            error_type=type(error).__name__,
            context=context,
            **kwargs
        )


def create_rag_logger(name: str) -> RAGLogger:
    """
    Create a RAG-specific logger instance.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        RAGLogger instance
    """
    return RAGLogger(name)


# Convenience function for quick setup
def quick_setup_logging(log_level: str = "INFO") -> None:
    """Quick setup for basic logging configuration."""
    setup_logging(
        log_level=log_level,
        console_output=True,
        file_output=False
    )
