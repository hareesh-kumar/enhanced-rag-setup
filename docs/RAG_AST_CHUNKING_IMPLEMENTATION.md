# AST-Based Chunking Implementation Guide

## Overview

This document provides a detailed implementation guide for AST (Abstract Syntax Tree) based chunking in the RAG system, based on the cAST research findings. AST-based chunking preserves syntactic integrity and improves retrieval accuracy by 13-16% compared to traditional character-based splitting.

## Core Concepts

### Abstract Syntax Tree Chunking Benefits

1. **Syntactic Integrity**: Respects language constructs and semantic boundaries
2. **Language Agnostic**: Works across different programming languages
3. **Self-contained Units**: Creates semantically coherent chunks
4. **Better Performance**: Improved retrieval and generation quality

### Tree-sitter Integration

Tree-sitter provides robust, incremental parsing for multiple programming languages:

```python
import tree_sitter
from tree_sitter import Language, Parser

# Language bindings
TREE_SITTER_LANGUAGES = {
    'python': 'tree-sitter-python',
    'javascript': 'tree-sitter-javascript',
    'typescript': 'tree-sitter-typescript',
    'java': 'tree-sitter-java',
    'go': 'tree-sitter-go',
    'rust': 'tree-sitter-rust',
    'cpp': 'tree-sitter-cpp',
    'csharp': 'tree-sitter-c-sharp',
    'php': 'tree-sitter-php',
    'ruby': 'tree-sitter-ruby'
}
```

## Implementation Architecture

### AST Chunker Class Structure

```python
class ASTChunker:
    def __init__(self, max_chunk_size: int = 1000, language: str = 'python'):
        self.max_chunk_size = max_chunk_size  # in tokens
        self.language = language
        self.parser = self._initialize_parser(language)
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
    
    def chunk_code(self, source_code: str, file_path: str) -> List[Dict]:
        """Main entry point for AST-based chunking"""
        
        # 1. Parse source code into AST
        tree = self.parser.parse(bytes(source_code, 'utf8'))
        
        # 2. Apply recursive chunking algorithm
        chunks = self._recursive_chunk(tree.root_node, source_code)
        
        # 3. Post-process chunks with metadata
        processed_chunks = []
        for i, chunk in enumerate(chunks):
            processed_chunk = self._create_chunk_metadata(
                chunk, source_code, file_path, i
            )
            processed_chunks.append(processed_chunk)
        
        return processed_chunks
    
    def _initialize_parser(self, language: str) -> Parser:
        """Initialize tree-sitter parser for the specified language"""
        if language not in TREE_SITTER_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")
        
        # Load language library
        language_lib = Language(TREE_SITTER_LANGUAGES[language])
        
        # Create parser
        parser = Parser()
        parser.set_language(language_lib)
        
        return parser
```

### Recursive Chunking Algorithm

```python
def _recursive_chunk(self, node, source_code: str) -> List[Dict]:
    """Implement cAST recursive split-then-merge algorithm"""
    
    # Base case: if node fits within size limit, return as single chunk
    node_text = self._extract_node_text(node, source_code)
    node_size = self._calculate_token_size(node_text)
    
    if node_size <= self.max_chunk_size:
        return [self._create_node_chunk(node, node_text)]
    
    # Recursive case: split node and process children
    child_chunks = []
    for child in node.children:
        child_chunks.extend(self._recursive_chunk(child, source_code))
    
    # Merge small adjacent chunks
    merged_chunks = self._merge_small_chunks(child_chunks)
    
    return merged_chunks

def _merge_small_chunks(self, chunks: List[Dict]) -> List[Dict]:
    """Greedy merging of small adjacent chunks"""
    if not chunks:
        return []
    
    merged = []
    current_chunk = chunks[0]
    current_size = current_chunk['token_size']
    
    for next_chunk in chunks[1:]:
        next_size = next_chunk['token_size']
        combined_size = current_size + next_size
        
        # If combining doesn't exceed limit, merge chunks
        if combined_size <= self.max_chunk_size:
            current_chunk = self._combine_chunks(current_chunk, next_chunk)
            current_size = combined_size
        else:
            # Save current chunk and start new one
            merged.append(current_chunk)
            current_chunk = next_chunk
            current_size = next_size
    
    # Add final chunk
    merged.append(current_chunk)
    return merged
```

### Node Type Analysis

```python
class ASTNodeAnalyzer:
    """Analyze AST nodes for semantic information"""
    
    # Define important node types for different languages
    IMPORTANT_NODE_TYPES = {
        'python': {
            'function_definition', 'class_definition', 'import_statement',
            'import_from_statement', 'if_statement', 'for_statement',
            'while_statement', 'try_statement', 'with_statement'
        },
        'javascript': {
            'function_declaration', 'function_expression', 'class_declaration',
            'import_statement', 'export_statement', 'if_statement',
            'for_statement', 'while_statement', 'try_statement'
        },
        'java': {
            'class_declaration', 'method_declaration', 'interface_declaration',
            'import_declaration', 'if_statement', 'for_statement',
            'while_statement', 'try_statement', 'catch_clause'
        }
    }
    
    def analyze_node(self, node, source_code: str) -> Dict:
        """Extract semantic information from AST node"""
        node_info = {
            'node_type': node.type,
            'start_line': node.start_point[0] + 1,
            'end_line': node.end_point[0] + 1,
            'start_char': node.start_byte,
            'end_char': node.end_byte,
            'is_important': node.type in self.IMPORTANT_NODE_TYPES.get(self.language, set()),
            'children_count': len(node.children),
            'depth': self._calculate_node_depth(node)
        }
        
        # Extract language-specific information
        if node.type == 'function_definition':
            node_info.update(self._analyze_function_node(node, source_code))
        elif node.type == 'class_definition':
            node_info.update(self._analyze_class_node(node, source_code))
        elif node.type in ['import_statement', 'import_from_statement']:
            node_info.update(self._analyze_import_node(node, source_code))
        
        return node_info
    
    def _analyze_function_node(self, node, source_code: str) -> Dict:
        """Extract function-specific information"""
        function_info = {
            'function_name': '',
            'parameters': [],
            'return_type': None,
            'decorators': [],
            'docstring': None
        }
        
        # Extract function name
        for child in node.children:
            if child.type == 'identifier':
                function_info['function_name'] = self._extract_node_text(child, source_code)
                break
        
        # Extract parameters
        for child in node.children:
            if child.type == 'parameters':
                function_info['parameters'] = self._extract_parameters(child, source_code)
                break
        
        # Extract docstring
        docstring = self._extract_docstring(node, source_code)
        if docstring:
            function_info['docstring'] = docstring
        
        return function_info
    
    def _analyze_class_node(self, node, source_code: str) -> Dict:
        """Extract class-specific information"""
        class_info = {
            'class_name': '',
            'base_classes': [],
            'methods': [],
            'attributes': [],
            'decorators': []
        }
        
        # Extract class name
        for child in node.children:
            if child.type == 'identifier':
                class_info['class_name'] = self._extract_node_text(child, source_code)
                break
        
        # Extract base classes
        for child in node.children:
            if child.type == 'argument_list':
                class_info['base_classes'] = self._extract_base_classes(child, source_code)
                break
        
        # Extract methods and attributes from class body
        for child in node.children:
            if child.type == 'block':
                methods, attributes = self._extract_class_members(child, source_code)
                class_info['methods'] = methods
                class_info['attributes'] = attributes
                break
        
        return class_info
```

### Chunk Quality Assessment

```python
class ChunkQualityAssessor:
    """Assess the quality of generated chunks"""
    
    def assess_chunk_quality(self, chunk: Dict) -> Dict:
        """Calculate quality metrics for a chunk"""
        content = chunk['content']
        ast_info = chunk.get('ast_info', {})
        
        quality_metrics = {
            'semantic_completeness': self._calculate_semantic_completeness(chunk),
            'syntactic_integrity': self._check_syntactic_integrity(content),
            'information_density': self._calculate_information_density(content),
            'boundary_quality': self._assess_boundary_quality(ast_info),
            'overall_score': 0.0
        }
        
        # Calculate overall quality score
        quality_metrics['overall_score'] = self._calculate_overall_score(quality_metrics)
        
        return quality_metrics
    
    def _calculate_semantic_completeness(self, chunk: Dict) -> float:
        """Measure how semantically complete the chunk is"""
        ast_info = chunk.get('ast_info', {})
        
        # Check if chunk contains complete constructs
        complete_constructs = 0
        total_constructs = 0
        
        for node_info in ast_info.get('nodes', []):
            if node_info.get('is_important', False):
                total_constructs += 1
                if self._is_construct_complete(node_info, chunk['content']):
                    complete_constructs += 1
        
        return complete_constructs / total_constructs if total_constructs > 0 else 1.0
    
    def _check_syntactic_integrity(self, content: str) -> float:
        """Check if the chunk is syntactically valid"""
        try:
            # Attempt to parse the chunk
            tree = self.parser.parse(bytes(content, 'utf8'))
            
            # Check for syntax errors
            if tree.root_node.has_error:
                return 0.0
            
            # Check bracket/parentheses balance
            if not self._check_bracket_balance(content):
                return 0.5
            
            return 1.0
        except Exception:
            return 0.0
    
    def _calculate_information_density(self, content: str) -> float:
        """Calculate the information density of the chunk"""
        lines = content.split('\n')
        
        # Count meaningful lines (non-empty, non-comment)
        meaningful_lines = 0
        total_lines = len(lines)
        
        for line in lines:
            stripped = line.strip()
            if stripped and not self._is_comment_line(stripped):
                meaningful_lines += 1
        
        return meaningful_lines / total_lines if total_lines > 0 else 0.0
```

### Integration with Existing System

```python
class HybridChunker:
    """Hybrid chunker that combines AST-based and traditional approaches"""
    
    def __init__(self):
        self.ast_chunker = ASTChunker()
        self.traditional_chunker = CodeParser()  # Existing implementation
        self.quality_assessor = ChunkQualityAssessor()
    
    def chunk_file(self, file_path: str, content: str) -> List[Dict]:
        """Choose best chunking strategy based on file characteristics"""
        
        file_ext = Path(file_path).suffix.lower()
        
        # Try AST-based chunking for supported languages
        if self._supports_ast_chunking(file_ext):
            try:
                ast_chunks = self.ast_chunker.chunk_code(content, file_path)
                
                # Assess quality of AST chunks
                quality_scores = []
                for chunk in ast_chunks:
                    quality = self.quality_assessor.assess_chunk_quality(chunk)
                    quality_scores.append(quality['overall_score'])
                
                avg_quality = sum(quality_scores) / len(quality_scores)
                
                # Use AST chunks if quality is good
                if avg_quality > 0.7:
                    return ast_chunks
                
            except Exception as e:
                logger.warning(f"AST chunking failed for {file_path}: {e}")
        
        # Fall back to traditional chunking
        return self.traditional_chunker.parse_file(file_path, content)
    
    def _supports_ast_chunking(self, file_ext: str) -> bool:
        """Check if file extension supports AST chunking"""
        supported_extensions = {
            '.py', '.js', '.ts', '.java', '.go', '.rs', 
            '.cpp', '.c', '.cs', '.php', '.rb'
        }
        return file_ext in supported_extensions
```

## Performance Optimization

### Caching Strategy

```python
class ASTCache:
    """Cache parsed ASTs to avoid recomputation"""
    
    def __init__(self, max_cache_size: int = 1000):
        self.cache = {}
        self.max_cache_size = max_cache_size
        self.access_times = {}
    
    def get_ast(self, file_path: str, content_hash: str):
        """Get cached AST if available"""
        cache_key = f"{file_path}:{content_hash}"
        
        if cache_key in self.cache:
            self.access_times[cache_key] = time.time()
            return self.cache[cache_key]
        
        return None
    
    def store_ast(self, file_path: str, content_hash: str, ast_tree):
        """Store AST in cache"""
        cache_key = f"{file_path}:{content_hash}"
        
        # Evict old entries if cache is full
        if len(self.cache) >= self.max_cache_size:
            self._evict_oldest()
        
        self.cache[cache_key] = ast_tree
        self.access_times[cache_key] = time.time()
    
    def _evict_oldest(self):
        """Evict least recently used entry"""
        oldest_key = min(self.access_times.keys(), 
                        key=lambda k: self.access_times[k])
        del self.cache[oldest_key]
        del self.access_times[oldest_key]
```

### Parallel Processing

```python
class ParallelASTChunker:
    """Process multiple files in parallel"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.chunker = ASTChunker()
    
    def chunk_files(self, file_contents: List[Tuple[str, str]]) -> List[List[Dict]]:
        """Process multiple files in parallel"""
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = []
            
            for file_path, content in file_contents:
                future = executor.submit(self.chunker.chunk_code, content, file_path)
                futures.append(future)
            
            results = []
            for future in as_completed(futures):
                try:
                    chunks = future.result()
                    results.append(chunks)
                except Exception as e:
                    logger.error(f"Error processing file: {e}")
                    results.append([])
            
            return results
```

## Testing and Validation

### Test Suite Structure

```python
class ASTChunkingTestSuite:
    def test_syntactic_integrity(self):
        """Test that chunks preserve syntactic boundaries"""
        
    def test_semantic_completeness(self):
        """Test that chunks contain complete semantic units"""
        
    def test_cross_language_consistency(self):
        """Test consistent behavior across languages"""
        
    def test_performance_benchmarks(self):
        """Test chunking performance on large files"""
        
    def test_quality_metrics(self):
        """Test chunk quality assessment"""
```

## Migration Path

### Gradual Rollout Strategy

1. **Phase 1**: Implement AST chunking for Python files only
2. **Phase 2**: Extend to JavaScript/TypeScript
3. **Phase 3**: Add support for Java, C#, Go
4. **Phase 4**: Full language support with quality assessment
5. **Phase 5**: Performance optimization and caching

### Backward Compatibility

- Maintain existing chunking API
- Add AST chunking as optional enhancement
- Provide quality-based fallback mechanism
- Support gradual migration of existing projects

---

*This implementation guide provides the foundation for significantly improved code chunking while maintaining system reliability and performance.*
