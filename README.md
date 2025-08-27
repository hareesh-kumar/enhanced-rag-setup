# Advanced RAG System for Code Analysis

A sophisticated Retrieval-Augmented Generation (RAG) system designed specifically for code analysis and understanding. This system uses tree-sitter for AST-based chunking, VoyageAI for embeddings, and ChromaDB for vector storage, with comprehensive support for modern and legacy programming languages.

## 🚀 Features

### Core Capabilities
- **AST-Based Chunking**: Uses tree-sitter to preserve syntactic integrity and create semantically coherent code chunks
- **Multi-Language Support**: Comprehensive support for Python, JavaScript/TypeScript, Java, C#, Go, Rust, PHP, Ruby
- **Legacy Technology Support**: Full support for ASP.NET Web Forms and Classic ASP
- **Advanced Metadata Extraction**: Rich metadata including function signatures, class definitions, complexity metrics, and design patterns
- **Vector Database Integration**: ChromaDB for persistent storage and efficient similarity search
- **High-Quality Embeddings**: VoyageAI integration for state-of-the-art code embeddings

### Advanced Features
- **Hybrid Chunking Strategy**: Combines AST-based and semantic chunking for optimal results
- **Quality Assessment**: Automatic chunk quality evaluation and filtering
- **Cross-Reference Analysis**: Tracks relationships between code elements across files
- **Parallel Processing**: Multi-threaded processing for large codebases
- **Incremental Indexing**: Only processes changed files for efficiency
- **Comprehensive Logging**: Detailed logging and monitoring capabilities

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Source Code   │───▶│  Tree-sitter     │───▶│   Code Chunks   │
│   Directory     │    │  AST Parser      │    │   + Metadata    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │  Metadata        │    │   VoyageAI      │
                       │  Extractor       │    │   Embeddings    │
                       └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │  Enhanced        │    │   ChromaDB      │
                       │  Metadata        │    │   Vector Store  │
                       └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
                                               ┌─────────────────┐
                                               │   Query         │
                                               │   Interface     │
                                               └─────────────────┘
```

## 📋 Prerequisites

- Python 3.8+
- VoyageAI API key
- Sufficient disk space for vector database storage
- Memory: 4GB+ recommended for large codebases

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd rag-only-codebase
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the system**
   ```bash
   # Edit config.yaml with your settings
   # Set your VoyageAI API key
   # Configure source code and vector database directories
   ```

## ⚙️ Configuration

The system is configured through `config.yaml`. Key configuration sections:

### Directories
- `source_code`: Path to your source code directory
- `vector_db`: Path where ChromaDB will store data
- `logs`: Path for log files
- `temp`: Path for temporary files

### VoyageAI
- `api_key`: Your VoyageAI API key
- `model`: Embedding model to use
- `batch_size`: Number of embeddings to process in parallel

### Processing
- `max_workers`: Number of parallel processing threads
- `max_file_size_mb`: Maximum file size to process
- `file_extensions`: File types to include/exclude

## 🚀 Quick Start (Working Commands)

### Step 1: Fix Dependencies
```bash
# Activate your virtual environment
rag-env\Scripts\activate

# Install compatible versions
pip install "numpy<2.0.0" --force-reinstall
pip install "structlog>=23.0.0,<24.0.0"
pip install chromadb==0.4.22
```

### Step 2: Index Your Codebase
```bash
# Navigate to src directory (IMPORTANT!)
cd src

# Index your codebase
python -m rag_system.index --config ../config.yaml
```

### Step 3: Query Your Code
```bash
# Interactive query mode (recommended)
python -m rag_system.query --config ../config.yaml --interactive

# Or single query
python -m rag_system.query --config ../config.yaml --query "your search query"
```

## 📋 Installation (Optional)

If you want to install the package:

### 1. Index Your Codebase

```bash
# Navigate to src directory first (IMPORTANT!)
cd src

# Index all files in the configured source directory
python -m rag_system.index --config ../config.yaml

# Index specific directory
python -m rag_system.index --config ../config.yaml --source-dir /path/to/code

# Force re-indexing (overwrites existing index)
python -m rag_system.index --config ../config.yaml --force
```

### Troubleshooting

If you get a "ModuleNotFoundError: No module named 'rag_system'" error:

1. **Make sure you've installed the package:**
   ```bash
   pip install -e .
   ```

2. **Or run from the src directory:**
   ```bash
   cd src
   python -m rag_system.index --config ../config.yaml
   ```

3. **Or add src to PYTHONPATH:**
   ```bash
   set PYTHONPATH=%PYTHONPATH%;src
   python -m rag_system.index --config config.yaml
   ```

### 2. Query the System

```bash
# Navigate to src directory first (IMPORTANT!)
cd src

# Interactive query mode
python -m rag_system.query --config ../config.yaml --interactive

# Single query
python -m rag_system.query --config ../config.yaml --query "How to implement authentication?"

# Query with filters
python -m rag_system.query --config ../config.yaml --query "database connection" --language python --complexity high
```

### 3. System Management

```bash
# Navigate to src directory first (IMPORTANT!)
cd src

# Check system status
python -m rag_system.status --config ../config.yaml

# View statistics
python -m rag_system.stats --config ../config.yaml

# Clean up temporary files
python -m rag_system.cleanup --config ../config.yaml
```

## 🔍 Query Examples

### Basic Queries
```bash
# Navigate to src directory first
cd src

# Find authentication implementations
python -m rag_system.query --config ../config.yaml --query "user authentication login"

# Find database-related code
python -m rag_system.query --config ../config.yaml --query "database connection string"

# Find specific function implementations
python -m rag_system.query --config ../config.yaml --query "calculate_total_price function"
```

### Advanced Queries with Filters
```bash
# Navigate to src directory first
cd src

# Find Python functions with high complexity
python -m rag_system.query --config ../config.yaml --query "data processing" --language python --complexity high

# Find JavaScript React components
python -m rag_system.query --config ../config.yaml --query "user interface" --language javascript --framework react

# Find C# classes with specific patterns
python -m rag_system.query --config ../config.yaml --query "repository pattern" --language csharp --pattern repository
```

## 📊 Supported Languages and Features

### Modern Languages
| Language | AST Support | Metadata Extraction | Special Features |
|----------|-------------|-------------------|------------------|
| Python   | ✅ Full     | ✅ Complete       | Decorators, Type hints |
| JavaScript | ✅ Full   | ✅ Complete       | ES6+, React, Vue |
| TypeScript | ✅ Full  | ✅ Complete       | Types, Interfaces |
| Java     | ✅ Full     | ✅ Complete       | Annotations, Generics |
| C#       | ✅ Full     | ✅ Complete       | Attributes, LINQ |
| Go       | ✅ Full     | ✅ Complete       | Interfaces, Goroutines |
| Rust     | ✅ Full     | ✅ Complete       | Traits, Macros |
| PHP      | ✅ Full     | ✅ Complete       | Namespaces, Traits |
| Ruby     | ✅ Full     | ✅ Complete       | Modules, Blocks |

### Legacy Technologies
| Technology | Support Level | Special Features |
|------------|---------------|------------------|
| ASP.NET Web Forms | ✅ Full | Server controls, ViewState, Postback |
| Classic ASP | ✅ Full | VBScript, JScript, Include files |
| VB.NET | ✅ Full | Code-behind, Event handlers |

## 🏗️ Project Structure

```
rag-only-codebase/
├── config.yaml                 # Configuration file
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── docs/                       # Documentation
├── src/                        # Source code
│   ├── rag_system/            # Main package
│   │   ├── __init__.py
│   │   ├── core/              # Core functionality
│   │   ├── chunking/          # Chunking strategies
│   │   ├── metadata/          # Metadata extraction
│   │   ├── parsers/           # Language parsers
│   │   ├── embeddings/        # VoyageAI integration
│   │   ├── storage/           # ChromaDB integration
│   │   ├── query/             # Query interface
│   │   └── utils/             # Utilities
│   └── tests/                 # Test suite
├── source_code/                # Your source code (configurable)
├── vector_db/                  # ChromaDB storage (configurable)
└── logs/                       # Log files (configurable)
```

## 🔧 Advanced Configuration

### Custom Chunking Strategies
```yaml
chunking:
  strategy: "hybrid"  # Options: ast, semantic, hybrid
  preserve_ast_boundaries: true
  quality_threshold: 0.7
```

### Performance Tuning
```yaml
performance:
  max_workers: 8  # Increase for more CPU cores
  memory_limit_mb: 4096  # Increase for large codebases
  enable_ast_cache: true
  ast_cache_size: 2000
```

### Metadata Extraction
```yaml
metadata:
  extract_functions: true
  extract_classes: true
  calculate_complexity: true
  extract_patterns: true
```

## 📈 Performance Characteristics

### Processing Speed
- **Small codebases** (<1000 files): 2-5 minutes
- **Medium codebases** (1000-10000 files): 10-30 minutes
- **Large codebases** (10000+ files): 1-4 hours

### Memory Usage
- **Base memory**: ~500MB
- **Per 1000 files**: +100-200MB
- **Peak during processing**: 2-4GB

### Storage Requirements
- **Vector database**: ~1-5MB per 1000 files
- **Metadata**: ~100-500KB per 1000 files
- **Logs**: Varies based on logging level

## 🐛 Troubleshooting

### Common Issues

1. **Tree-sitter Language Not Found**
   ```bash
   # Reinstall tree-sitter languages
   pip uninstall tree-sitter-*
   pip install -r requirements.txt
   ```

2. **VoyageAI API Errors**
   - Verify API key in config.yaml
   - Check API quota and limits
   - Ensure internet connectivity

3. **Memory Issues**
   - Reduce max_workers in config
   - Enable batch processing
   - Increase memory_limit_mb

4. **Slow Processing**
   - Enable AST caching
   - Increase max_workers
   - Use incremental indexing

### Debug Mode
```bash
# Enable debug logging
python -m rag_system.index --config config.yaml --debug

# View detailed logs
tail -f logs/rag_system.log
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=rag_system

# Run specific test categories
pytest tests/test_chunking.py
pytest tests/test_metadata.py
pytest tests/test_embeddings.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Tree-sitter**: For robust AST parsing
- **VoyageAI**: For high-quality embeddings
- **ChromaDB**: For vector database functionality
- **Research Community**: For AST-based chunking insights

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the documentation
3. Open an issue on GitHub
4. Check the logs for detailed error information

---

**Happy coding analysis! 🚀**
