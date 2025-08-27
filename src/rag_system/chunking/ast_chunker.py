"""
AST-based chunking using tree-sitter.
Creates semantically coherent code chunks while preserving syntactic boundaries.
"""

import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from tree_sitter_language_pack import get_language
from tree_sitter import Parser, Node
import tiktoken
from tqdm import tqdm

from ..core.logger import create_rag_logger
from ..metadata.models import (
    EnhancedChunkMetadata, PositionInfo, ChunkType, FunctionSignature,
    ClassDefinition, ImportStatement, VariableDeclaration
)


class ASTChunker:
    """AST-based chunker using tree-sitter."""
    
    # Language mapping for tree-sitter
    LANGUAGE_MAP = {
        'python': 'python',
        'js': 'javascript',
        'jsx': 'javascript',
        'ts': 'typescript',
        'tsx': 'typescript',
        'java': 'java',
        'cs': 'c_sharp',
        'vb': 'c_sharp',  # VB.NET uses C# grammar
        'go': 'go',
        'rs': 'rust',
        'php': 'php',
        'rb': 'ruby',
        'cpp': 'cpp',
        'c': 'cpp',
        'h': 'cpp',
        'hpp': 'cpp'
    }
    
    # Important node types for different languages
    IMPORTANT_NODE_TYPES = {
        'python': {
            'function_definition', 'class_definition', 'import_statement',
            'import_from_statement', 'if_statement', 'for_statement',
            'while_statement', 'try_statement', 'with_statement',
            'async_function_def', 'decorated_definition'
        },
        'javascript': {
            'function_declaration', 'function_expression', 'class_declaration',
            'method_definition', 'import_statement', 'export_statement',
            'if_statement', 'for_statement', 'while_statement',
            'try_statement', 'arrow_function'
        },
        'typescript': {
            'function_declaration', 'function_expression', 'class_declaration',
            'method_definition', 'import_statement', 'export_statement',
            'if_statement', 'for_statement', 'while_statement',
            'try_statement', 'arrow_function', 'interface_declaration',
            'type_alias_declaration', 'enum_declaration'
        },
        'java': {
            'class_declaration', 'method_declaration', 'interface_declaration',
            'import_declaration', 'if_statement', 'for_statement',
            'while_statement', 'try_statement', 'catch_clause',
            'constructor_declaration', 'field_declaration'
        },
        'c_sharp': {
            'class_declaration', 'method_declaration', 'interface_declaration',
            'using_directive', 'if_statement', 'for_statement',
            'while_statement', 'try_statement', 'catch_clause',
            'constructor_declaration', 'field_declaration',
            'property_declaration', 'namespace_declaration'
        },
        'go': {
            'function_declaration', 'method_declaration', 'type_declaration',
            'import_declaration', 'if_statement', 'for_statement',
            'select_statement', 'switch_statement', 'defer_statement',
            'go_statement', 'struct_type', 'interface_type'
        },
        'rust': {
            'function_item', 'impl_item', 'struct_item', 'enum_item',
            'use_declaration', 'if_expression', 'for_expression',
            'while_expression', 'loop_expression', 'match_expression',
            'trait_item', 'mod_item'
        }
    }
    
    def __init__(self, max_chunk_size: int = 1000, min_chunk_size: int = 100):
        """
        Initialize AST chunker.
        
        Args:
            max_chunk_size: Maximum chunk size in tokens
            min_chunk_size: Minimum chunk size in tokens
        """
        self.max_chunk_size = max_chunk_size
        self.min_chunk_size = min_chunk_size
        self.logger = create_rag_logger(__name__)
        
        # Initialize tokenizer
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        except Exception as e:
            self.logger.warning(f"Failed to load tiktoken, using fallback: {e}")
            self.tokenizer = None
        
        # Initialize parsers for each language
        self.parsers = {}
        self._initialize_parsers()
    
    def _initialize_parsers(self) -> None:
        """Initialize tree-sitter parsers for supported languages using language pack."""
        try:
            # Create parsers for each language using the language pack
            for lang_name, lang_id in self.LANGUAGE_MAP.items():
                try:
                    # Get language from the language pack
                    language = get_language(lang_id)
                    if language:
                        parser = Parser()
                        parser.set_language(language)
                        self.parsers[lang_name] = parser
                        self.logger.debug(f"Initialized parser for {lang_name}")
                    else:
                        self.logger.warning(f"Language {lang_id} not found in language pack")
                except Exception as e:
                    self.logger.warning(f"Failed to initialize parser for {lang_name}: {e}")
                    
        except Exception as e:
            self.logger.error(f"Failed to initialize tree-sitter parsers: {e}")
            raise
    
    def chunk_code(self, source_code: str, file_path: str, language: str) -> List[Dict[str, Any]]:
        """
        Chunk source code using AST analysis.
        
        Args:
            source_code: Source code content
            file_path: Path to the source file
            language: Programming language
            
        Returns:
            List of chunks with metadata
        """
        start_time = time.time()
        self.logger.log_processing_start("AST chunking", file_path=file_path, language=language)
        
        try:
            # Get parser for language
            parser = self._get_parser(file_path, language)
            if not parser:
                self.logger.warning(f"No parser available for {language}, falling back to basic chunking")
                return self._fallback_chunking(source_code, file_path, language)
            
            # Parse source code
            tree = parser.parse(bytes(source_code, 'utf8'))
            if tree.root_node.has_error:
                self.logger.warning(f"Parsing errors in {file_path}, using fallback chunking")
                return self._fallback_chunking(source_code, file_path, language)
            
            # Apply recursive chunking algorithm
            chunks = self._recursive_chunk(tree.root_node, source_code, file_path, language)
            
            # Post-process chunks
            processed_chunks = []
            for i, chunk in enumerate(chunks):
                processed_chunk = self._create_chunk_metadata(
                    chunk, source_code, file_path, language, i
                )
                processed_chunks.append(processed_chunk)
            
            duration = time.time() - start_time
            self.logger.log_processing_complete("AST chunking", duration, 
                                             file_path=file_path, chunks_count=len(processed_chunks))
            
            return processed_chunks
            
        except Exception as e:
            self.logger.log_error_with_context(e, {"file_path": file_path, "language": language})
            self.logger.warning(f"AST chunking failed for {file_path}, using fallback: {e}")
            return self._fallback_chunking(source_code, file_path, language)
    
    def _get_parser(self, file_path: str, language: str) -> Optional[Parser]:
        """Get appropriate parser for file using language pack."""
        # Try to determine language from file extension
        file_ext = Path(file_path).suffix.lower()
        
        # Map file extensions to language IDs
        ext_to_lang = {
            '.py': 'python',
            '.js': 'javascript',
            '.jsx': 'javascript',
            '.ts': 'typescript',
            '.tsx': 'typescript',
            '.java': 'java',
            '.cs': 'c_sharp',
            '.vb': 'c_sharp',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby',
            '.cpp': 'cpp',
            '.c': 'cpp',
            '.h': 'cpp',
            '.hpp': 'cpp'
        }
        
        # Try to get parser by file extension first
        if file_ext in ext_to_lang:
            lang_id = ext_to_lang[file_ext]
            if lang_id in self.parsers:
                return self.parsers[lang_id]
        
        # Try language parameter
        if language in self.parsers:
            return self.parsers[language]
        
        # Try to map language to parser
        for lang_name, parser in self.parsers.items():
            if lang_name.lower() in language.lower():
                return parser
        
        return None
    
    def _recursive_chunk(self, node: Node, source_code: str, file_path: str, language: str) -> List[Dict[str, Any]]:
        """Implement recursive split-then-merge algorithm."""
        # Base case: if node fits within size limit, return as single chunk
        node_text = self._extract_node_text(node, source_code)
        node_size = self._calculate_token_size(node_text)
        
        if node_size <= self.max_chunk_size:
            return [self._create_node_chunk(node, node_text, file_path, language)]
        
        # Recursive case: split node and process children
        child_chunks = []
        for child in node.children:
            child_chunks.extend(self._recursive_chunk(child, source_code, file_path, language))
        
        # Merge small adjacent chunks
        merged_chunks = self._merge_small_chunks(child_chunks)
        
        return merged_chunks
    
    def _merge_small_chunks(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Greedy merging of small adjacent chunks."""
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
    
    def _extract_node_text(self, node: Node, source_code: str) -> str:
        """Extract text content from AST node."""
        start_byte = node.start_byte
        end_byte = node.end_byte
        return source_code[start_byte:end_byte]
    
    def _calculate_token_size(self, text: str) -> int:
        """Calculate token size of text."""
        if self.tokenizer:
            try:
                return len(self.tokenizer.encode(text))
            except Exception:
                pass
        
        # Fallback: approximate token count (roughly 4 characters per token)
        return len(text) // 4
    
    def _create_node_chunk(self, node: Node, text: str, file_path: str, language: str) -> Dict[str, Any]:
        """Create chunk from AST node."""
        return {
            'content': text,
            'node_type': node.type,
            'start_line': node.start_point[0] + 1,
            'end_line': node.end_point[0] + 1,
            'start_char': node.start_byte,
            'end_char': node.end_byte,
            'token_size': self._calculate_token_size(text),
            'file_path': file_path,
            'language': language,
            'ast_info': self._analyze_node(node, text, language)
        }
    
    def _combine_chunks(self, chunk1: Dict[str, Any], chunk2: Dict[str, Any]) -> Dict[str, Any]:
        """Combine two chunks."""
        return {
            'content': chunk1['content'] + '\n' + chunk2['content'],
            'node_type': f"{chunk1['node_type']}+{chunk2['node_type']}",
            'start_line': chunk1['start_line'],
            'end_line': chunk2['end_line'],
            'start_char': chunk1['start_char'],
            'end_char': chunk2['end_char'],
            'token_size': chunk1['token_size'] + chunk2['token_size'],
            'file_path': chunk1['file_path'],
            'language': chunk1['language'],
            'ast_info': {**chunk1['ast_info'], **chunk2['ast_info']}
        }
    
    def _analyze_node(self, node: Node, text: str, language: str) -> Dict[str, Any]:
        """Analyze AST node for semantic information."""
        node_info = {
            'node_type': node.type,
            'start_line': node.start_point[0] + 1,
            'end_line': node.end_point[0] + 1,
            'start_char': node.start_byte,
            'end_char': node.end_byte,
            'is_important': node.type in self.IMPORTANT_NODE_TYPES.get(language, set()),
            'children_count': len(node.children),
            'depth': self._calculate_node_depth(node)
        }
        
        # Extract language-specific information
        if node.type == 'function_definition':
            node_info.update(self._analyze_function_node(node, text, language))
        elif node.type == 'class_definition':
            node_info.update(self._analyze_class_node(node, text, language))
        elif node.type in ['import_statement', 'import_from_statement']:
            node_info.update(self._analyze_import_node(node, text, language))
        
        return node_info
    
    def _calculate_node_depth(self, node: Node) -> int:
        """Calculate depth of node in AST."""
        depth = 0
        current = node.parent
        while current:
            depth += 1
            current = current.parent
        return depth
    
    def _analyze_function_node(self, node: Node, text: str, language: str) -> Dict[str, Any]:
        """Extract function-specific information."""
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
                function_info['function_name'] = self._extract_node_text(child, text)
                break
        
        # Extract parameters
        for child in node.children:
            if child.type == 'parameters':
                function_info['parameters'] = self._extract_parameters(child, text)
                break
        
        # Extract docstring
        docstring = self._extract_docstring(node, text)
        if docstring:
            function_info['docstring'] = docstring
        
        return function_info
    
    def _analyze_class_node(self, node: Node, text: str, language: str) -> Dict[str, Any]:
        """Extract class-specific information."""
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
                class_info['class_name'] = self._extract_node_text(child, text)
                break
        
        # Extract base classes
        for child in node.children:
            if child.type == 'argument_list':
                class_info['base_classes'] = self._extract_base_classes(child, text)
                break
        
        return class_info
    
    def _analyze_import_node(self, node: Node, text: str, language: str) -> Dict[str, Any]:
        """Extract import-specific information."""
        import_info = {
            'module': '',
            'imports': [],
            'import_type': 'named'
        }
        
        # Extract module name
        for child in node.children:
            if child.type == 'identifier':
                import_info['module'] = self._extract_node_text(child, text)
                break
        
        return import_info
    
    def _extract_parameters(self, node: Node, text: str) -> List[str]:
        """Extract parameter names from parameters node."""
        params = []
        for child in node.children:
            if child.type == 'identifier':
                params.append(self._extract_node_text(child, text))
        return params
    
    def _extract_base_classes(self, node: Node, text: str) -> List[str]:
        """Extract base class names from argument list."""
        bases = []
        for child in node.children:
            if child.type == 'identifier':
                bases.append(self._extract_node_text(child, text))
        return bases
    
    def _extract_docstring(self, node: Node, text: str) -> Optional[str]:
        """Extract docstring from function/class node."""
        # This is a simplified implementation
        # In practice, you'd need language-specific logic
        return None
    
    def _create_chunk_metadata(self, chunk: Dict[str, Any], source_code: str, 
                              file_path: str, language: str, chunk_index: int) -> Dict[str, Any]:
        """Create enhanced metadata for chunk."""
        # Create position info
        position = PositionInfo(
            start_line=chunk['start_line'],
            end_line=chunk['end_line'],
            start_char=chunk['start_char'],
            end_char=chunk['end_char']
        )
        
        # Determine chunk type
        chunk_type = self._determine_chunk_type(chunk, language)
        
        # Create metadata
        metadata = EnhancedChunkMetadata(
            file_path=file_path,
            language=language,
            chunk_index=chunk_index,
            chunk_type=chunk_type,
            position=position,
            ast_node_types=[chunk['node_type']],
            chunk_size_tokens=chunk['token_size'],
            chunk_size_chars=len(chunk['content'])
        )
        
        return {
            'content': chunk['content'],
            'metadata': metadata,
            'ast_info': chunk['ast_info']
        }
    
    def _determine_chunk_type(self, chunk: Dict[str, Any], language: str) -> ChunkType:
        """Determine the type of chunk based on content and language."""
        content = chunk['content'].lower()
        node_type = chunk['node_type'].lower()
        
        if 'function' in node_type or 'method' in node_type:
            return ChunkType.CODE
        elif 'class' in node_type:
            return ChunkType.CODE
        elif 'import' in node_type:
            return ChunkType.CODE
        elif 'html' in content or 'xml' in content:
            return ChunkType.MARKUP
        elif 'config' in content or 'setting' in content:
            return ChunkType.CONFIG
        elif 'comment' in content or 'doc' in content:
            return ChunkType.DOCUMENTATION
        else:
            return ChunkType.CODE
    
    def _fallback_chunking(self, source_code: str, file_path: str, language: str) -> List[Dict[str, Any]]:
        """Fallback chunking when AST parsing fails."""
        self.logger.info(f"Using fallback chunking for {file_path}")
        
        # Simple character-based chunking
        chunk_size = self.max_chunk_size * 4  # Approximate character size
        chunks = []
        
        for i in range(0, len(source_code), chunk_size):
            chunk_content = source_code[i:i + chunk_size]
            chunk = {
                'content': chunk_content,
                'metadata': EnhancedChunkMetadata(
                    file_path=file_path,
                    language=language,
                    chunk_index=len(chunks),
                    chunk_type=ChunkType.CODE,
                    position=PositionInfo(
                        start_line=1 + (i // 80),  # Rough estimate
                        end_line=1 + ((i + len(chunk_content)) // 80),
                        start_char=i,
                        end_char=i + len(chunk_content)
                    ),
                    chunk_size_tokens=self._calculate_token_size(chunk_content),
                    chunk_size_chars=len(chunk_content)
                ),
                'ast_info': {'node_type': 'fallback_chunk'}
            }
            chunks.append(chunk)
        
        return chunks
