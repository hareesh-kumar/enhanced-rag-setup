"""
Command-line interface for the RAG system.
Provides easy access to indexing, querying, and system management.
"""

import click
import json
from pathlib import Path
from typing import Optional, Dict, Any
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax

from .core.config import load_config
from .core.rag_engine import RAGEngine
from .core.logger import setup_logging

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Advanced RAG System for Code Analysis"""
    pass


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
@click.option('--source-dir', '-s', help='Source code directory (overrides config)')
@click.option('--force', '-f', is_flag=True, help='Force reprocessing of all files')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
def index(config: str, source_dir: Optional[str], force: bool, verbose: bool):
    """Index a codebase for RAG analysis."""
    try:
        # Load configuration
        console.print(f"[blue]Loading configuration from {config}...[/blue]")
        config_obj = load_config(config)
        
        # Setup logging
        log_level = "DEBUG" if verbose else config_obj.logging.level
        setup_logging(
            log_level=log_level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        # Process codebase
        console.print("\n[green]Starting codebase indexing...[/green]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Processing codebase...", total=None)
            
            result = rag_engine.process_codebase(
                source_dir=source_dir,
                force=force
            )
            
            progress.update(task, description="Processing completed!")
        
        # Display results
        if result["status"] == "success":
            display_indexing_results(result)
        else:
            console.print(f"[red]Indexing failed: {result.get('error', 'Unknown error')}[/red]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
@click.option('--query', '-q', help='Query text')
@click.option('--top-k', '-k', default=5, help='Number of results to return')
@click.option('--language', '-l', help='Filter by programming language')
@click.option('--complexity', help='Filter by complexity (low/medium/high)')
@click.option('--interactive', '-i', is_flag=True, help='Interactive query mode')
def query(config: str, query: Optional[str], top_k: int, language: Optional[str], 
          complexity: Optional[str], interactive: bool):
    """Query the RAG system."""
    try:
        # Load configuration
        config_obj = load_config(config)
        
        # Setup logging
        setup_logging(
            log_level=config_obj.logging.level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        if interactive:
            run_interactive_query(rag_engine, top_k)
        else:
            if not query:
                console.print("[red]Error: Query text is required unless using interactive mode[/red]")
                raise click.Abort()
            
            # Build filters
            filters = {}
            if language:
                filters['language'] = language
            if complexity:
                filters['complexity_score'] = complexity
            
            # Execute query
            console.print(f"[blue]Executing query: {query}[/blue]")
            results = rag_engine.query(query, top_k=top_k, filters=filters)
            
            # Display results
            display_query_results(results, query)
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
def status(config: str):
    """Get system status and health information."""
    try:
        # Load configuration
        config_obj = load_config(config)
        
        # Setup logging
        setup_logging(
            log_level=config_obj.logging.level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            total=None
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        # Get status
        status_info = rag_engine.get_system_status()
        display_system_status(status_info)
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
def stats(config: str):
    """Get detailed system statistics."""
    try:
        # Load configuration
        config_obj = load_config(config)
        
        # Setup logging
        setup_logging(
            log_level=config_obj.logging.level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            total=None
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        # Get statistics
        stats_info = rag_engine.get_statistics()
        display_system_statistics(stats_info)
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
@click.option('--backup-path', help='Backup directory path')
def backup(config: str, backup_path: Optional[str]):
    """Create backup of the vector database."""
    try:
        # Load configuration
        config_obj = load_config(config)
        
        # Setup logging
        setup_logging(
            log_level=config_obj.logging.level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            total=None
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        # Create backup
        console.print("[blue]Creating database backup...[/blue]")
        success = rag_engine.backup_database(backup_path)
        
        if success:
            console.print("[green]Backup created successfully![/green]")
        else:
            console.print("[red]Backup failed![/red]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
@click.option('--confirm', is_flag=True, help='Skip confirmation prompt')
def reset(config: str, confirm: bool):
    """Reset the vector database (clear all data)."""
    try:
        # Load configuration
        config_obj = load_config(config)
        
        # Setup logging
        setup_logging(
            log_level=config_obj.logging.level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Confirm reset
        if not confirm:
            if not Confirm.ask("Are you sure you want to reset the database? This will delete ALL data!"):
                console.print("[yellow]Reset cancelled.[/yellow]")
                return
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            total=None
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        # Reset database
        console.print("[red]Resetting database...[/red]")
        success = rag_engine.reset_database()
        
        if success:
            console.print("[green]Database reset successfully![/green]")
        else:
            console.print("[red]Database reset failed![/red]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


@cli.command()
@click.option('--config', '-c', default='config.yaml', help='Configuration file path')
def cleanup(config: str):
    """Clean up temporary files and caches."""
    try:
        # Load configuration
        config_obj = load_config(config)
        
        # Setup logging
        setup_logging(
            log_level=config_obj.logging.level,
            log_file=str(config_obj.get_logs_path() / "rag_system.log"),
            console_output=True,
            file_output=config_obj.logging.file_logging
        )
        
        # Initialize RAG engine
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            total=None
        ) as progress:
            task = progress.add_task("Initializing RAG Engine...", total=None)
            rag_engine = RAGEngine(config_obj)
            progress.update(task, description="RAG Engine initialized successfully!")
        
        # Cleanup
        console.print("[blue]Cleaning up temporary files and caches...[/blue]")
        success = rag_engine.cleanup()
        
        if success:
            console.print("[green]Cleanup completed successfully![/green]")
        else:
            console.print("[red]Cleanup failed![/red]")
            
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise click.Abort()


def display_indexing_results(result: Dict[str, Any]):
    """Display indexing results in a nice format."""
    table = Table(title="Indexing Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Status", result["status"])
    table.add_row("Source Directory", result["source_directory"])
    table.add_row("Files Processed", str(result["files_processed"]))
    table.add_row("Files Failed", str(result["files_failed"]))
    table.add_row("Total Chunks Created", str(result["total_chunks_created"]))
    table.add_row("Processing Duration", f"{result['processing_duration']:.2f}s")
    table.add_row("Avg Chunks per File", f"{result['average_chunks_per_file']:.1f}")
    
    console.print(table)


def display_query_results(results: list, query: str):
    """Display query results in a nice format."""
    if not results:
        console.print("[yellow]No results found.[/yellow]")
        return
    
    console.print(f"\n[green]Found {len(results)} results for query: {query}[/green]\n")
    
    for i, result in enumerate(results, 1):
        # Create result panel
        content = Panel(
            Syntax(result['content'], "text", theme="monokai", line_numbers=True),
            title=f"Result {i} (Similarity: {result['similarity']:.3f})",
            border_style="blue"
        )
        console.print(content)
        
        # Display metadata
        metadata = result['metadata']
        meta_table = Table(title="Metadata", show_header=False)
        meta_table.add_column("Field", style="cyan")
        meta_table.add_column("Value", style="white")
        
        meta_table.add_row("File", metadata.get('file_path', 'N/A'))
        meta_table.add_row("Language", metadata.get('language', 'N/A'))
        meta_table.add_row("Chunk Type", metadata.get('chunk_type', 'N/A'))
        meta_table.add_row("Lines", f"{metadata.get('start_line', 'N/A')}-{metadata.get('end_line', 'N/A')}")
        meta_table.add_row("Complexity", str(metadata.get('complexity_score', 'N/A')))
        
        console.print(meta_table)
        console.print("\n" + "="*80 + "\n")


def display_system_status(status: Dict[str, Any]):
    """Display system status information."""
    table = Table(title="System Status")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details", style="white")
    
    # Overall status
    rag_status = status.get("rag_engine", "unknown")
    status_color = "green" if rag_status == "healthy" else "yellow" if rag_status == "degraded" else "red"
    table.add_row("RAG Engine", f"[{status_color}]{rag_status}[/{status_color}]", "")
    
    # Component status
    components = status.get("components", {})
    for component, comp_status in components.items():
        if "unhealthy" in str(comp_status):
            status_color = "red"
        elif "healthy" in str(comp_status):
            status_color = "green"
        else:
            status_color = "yellow"
        
        table.add_row(component, f"[{status_color}]{comp_status}[/{status_color}]", "")
    
    console.print(table)
    
    # Collection stats
    if "collection_stats" in status:
        console.print("\n[blue]Collection Statistics:[/blue]")
        stats = status["collection_stats"]
        if "error" not in stats:
            stats_table = Table(show_header=False)
            stats_table.add_column("Field", style="cyan")
            stats_table.add_column("Value", style="white")
            
            for key, value in stats.items():
                stats_table.add_row(key.replace("_", " ").title(), str(value))
            
            console.print(stats_table)


def display_system_statistics(stats: Dict[str, Any]):
    """Display detailed system statistics."""
    if "error" in stats:
        console.print(f"[red]Error retrieving statistics: {stats['error']}[/red]")
        return
    
    # Collection statistics
    if "collection" in stats:
        console.print("[blue]Collection Statistics:[/blue]")
        collection_stats = stats["collection"]
        if "error" not in collection_stats:
            table = Table(show_header=False)
            table.add_column("Field", style="cyan")
            table.add_column("Value", style="white")
            
            for key, value in collection_stats.items():
                table.add_row(key.replace("_", " ").title(), str(value))
            
            console.print(table)
    
    # Model information
    if "model" in stats:
        console.print("\n[blue]Model Information:[/blue]")
        model_stats = stats["model"]
        if "error" not in model_stats:
            table = Table(show_header=False)
            table.add_column("Field", style="cyan")
            table.add_column("Value", style="white")
            
            for key, value in model_stats.items():
                table.add_row(key.replace("_", " ").title(), str(value))
            
            console.print(table)
    
    # Processing statistics
    if "processing" in stats:
        console.print("\n[blue]Processing Statistics:[/blue]")
        processing_stats = stats["processing"]
        table = Table(show_header=False)
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="white")
        
        for key, value in processing_stats.items():
            table.add_row(key.replace("_", " ").title(), str(value))
        
        console.print(table)


def run_interactive_query(rag_engine: RAGEngine, top_k: int):
    """Run interactive query mode."""
    console.print("[green]Interactive Query Mode[/green]")
    console.print("Type 'quit' to exit\n")
    
    while True:
        try:
            # Get query from user
            query_text = Prompt.ask("[blue]Enter your query[/blue]")
            
            if query_text.lower() in ['quit', 'exit', 'q']:
                console.print("[yellow]Goodbye![/yellow]")
                break
            
            if not query_text.strip():
                continue
            
            # Execute query
            console.print(f"[blue]Executing query: {query_text}[/blue]")
            results = rag_engine.query(query_text, top_k=top_k)
            
            # Display results
            display_query_results(results, query_text)
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")


if __name__ == '__main__':
    cli()
