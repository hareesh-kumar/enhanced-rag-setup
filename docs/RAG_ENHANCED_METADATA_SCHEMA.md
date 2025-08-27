# Enhanced RAG Metadata Schema Design

## Overview

This document defines the comprehensive metadata schema for the enhanced RAG chunking system. The schema captures syntactic, semantic, and relationship information to improve retrieval accuracy and generation quality.

## Core Metadata Structure

```python
@dataclass
class EnhancedChunkMetadata:
    # Core identification
    file_path: str
    language: str
    chunk_index: int
    chunk_type: str  # 'code', 'markup', 'config', 'documentation'
    
    # Position tracking
    start_line: int
    end_line: int
    start_char: int
    end_char: int
    
    # Syntactic metadata
    ast_node_types: List[str]  # ['function_definition', 'class_definition']
    function_signatures: List[str]
    class_names: List[str]
    variable_declarations: List[str]
    import_statements: List[str]
    
    # Semantic metadata
    complexity_score: float
    semantic_density: float  # ratio of meaningful code to total content
    dependency_count: int
    external_references: List[str]
    
    # Language-specific metadata
    framework_patterns: List[str]  # ['mvc_controller', 'react_component']
    design_patterns: List[str]     # ['singleton', 'factory', 'observer']
    
    # Relationship metadata
    parent_chunks: List[str]       # chunks this depends on
    child_chunks: List[str]        # chunks that depend on this
    sibling_chunks: List[str]      # related chunks in same file
    
    # Quality metrics
    code_to_comment_ratio: float
    test_coverage_indicators: List[str]
    documentation_quality: float
    
    # Legacy-specific metadata (optional)
    aspnet_metadata: Optional[Dict] = None
    classic_asp_metadata: Optional[Dict] = None
```

## Language-Specific Metadata Extensions

### ASP.NET Web Forms Metadata

```python
@dataclass
class AspNetMetadata:
    page_directive: Dict[str, str] = field(default_factory=dict)
    # Example: {
    #     'language': 'C#',
    #     'codebehind': 'Default.aspx.cs',
    #     'inherits': 'WebApplication1._Default',
    #     'masterpagefile': '~/Site.Master'
    # }
    
    server_controls: List[Dict[str, Any]] = field(default_factory=list)
    # Example: [{
    #     'id': 'GridView1',
    #     'type': 'asp:GridView',
    #     'events': ['RowDataBound', 'SelectedIndexChanged'],
    #     'data_source': 'SqlDataSource1',
    #     'properties': {'AllowPaging': 'true', 'PageSize': '10'}
    # }]
    
    viewstate_usage: bool = False
    postback_controls: List[str] = field(default_factory=list)
    validation_controls: List[Dict[str, str]] = field(default_factory=list)
    data_sources: List[Dict[str, str]] = field(default_factory=list)
    
    # Code-behind relationships
    event_handlers: List[Dict[str, str]] = field(default_factory=list)
    # Example: [{
    #     'control_id': 'Button1',
    #     'event': 'Click',
    #     'handler': 'Button1_Click'
    # }]
    
    page_lifecycle_methods: List[str] = field(default_factory=list)
    # ['Page_Load', 'Page_Init', 'Page_PreRender']
```

### Classic ASP Metadata

```python
@dataclass
class ClassicAspMetadata:
    script_language: str = 'VBScript'  # 'VBScript' or 'JScript'
    
    include_files: List[str] = field(default_factory=list)
    # ['<!--#include file="common.inc"-->', '<!--#include virtual="/includes/db.asp"-->']
    
    session_variables: List[str] = field(default_factory=list)
    # ['Session("UserID")', 'Session("UserRole")']
    
    application_variables: List[str] = field(default_factory=list)
    # ['Application("ConnectionString")', 'Application("AppVersion")']
    
    database_connections: List[Dict[str, str]] = field(default_factory=list)
    # Example: [{
    #     'type': 'ADODB.Connection',
    #     'connection_string': 'Provider=SQLOLEDB;Server=...',
    #     'variable_name': 'conn'
    # }]
    
    com_objects: List[Dict[str, str]] = field(default_factory=list)
    # Example: [{
    #     'prog_id': 'Excel.Application',
    #     'variable_name': 'xlApp',
    #     'usage': 'file_generation'
    # }]
    
    server_side_blocks: List[Dict[str, Any]] = field(default_factory=list)
    # Example: [{
    #     'type': 'script',  # 'script' or 'expression'
    #     'language': 'VBScript',
    #     'start_line': 10,
    #     'end_line': 25,
    #     'content_type': 'function_definition'
    # }]
```

### Modern Framework Metadata

```python
@dataclass
class ReactMetadata:
    component_type: str = 'functional'  # 'functional' or 'class'
    hooks_used: List[str] = field(default_factory=list)
    # ['useState', 'useEffect', 'useContext']
    
    props_interface: Dict[str, str] = field(default_factory=dict)
    # {'name': 'string', 'age': 'number', 'onClick': '() => void'}
    
    state_variables: List[str] = field(default_factory=list)
    # ['count', 'isLoading', 'userData']
    
    lifecycle_methods: List[str] = field(default_factory=list)
    # ['componentDidMount', 'componentWillUnmount'] for class components
    
    jsx_elements: List[str] = field(default_factory=list)
    # ['div', 'button', 'CustomComponent']

@dataclass
class DotNetMetadata:
    namespace: str = ''
    class_type: str = ''  # 'class', 'interface', 'struct', 'enum'
    access_modifiers: List[str] = field(default_factory=list)
    # ['public', 'private', 'protected', 'internal']
    
    inheritance: List[str] = field(default_factory=list)
    # ['BaseClass', 'IInterface1', 'IInterface2']
    
    attributes: List[str] = field(default_factory=list)
    # ['[Serializable]', '[DataContract]', '[Route("api/[controller]")]']
    
    using_statements: List[str] = field(default_factory=list)
    # ['System', 'System.Collections.Generic', 'Microsoft.AspNetCore.Mvc']
```

## Relationship Metadata

### Dependency Relationships

```python
@dataclass
class DependencyMetadata:
    import_dependencies: List[Dict[str, str]] = field(default_factory=list)
    # Example: [{
    #     'module': 'react',
    #     'imports': ['useState', 'useEffect'],
    #     'import_type': 'named'
    # }]
    
    inheritance_chain: List[str] = field(default_factory=list)
    # ['BaseController', 'Controller', 'ControllerBase']
    
    interface_implementations: List[str] = field(default_factory=list)
    # ['IDisposable', 'IComparable<T>']
    
    composition_relationships: List[Dict[str, str]] = field(default_factory=list)
    # Example: [{
    #     'property': 'dbContext',
    #     'type': 'ApplicationDbContext',
    #     'relationship': 'composition'
    # }]
    
    cross_file_references: List[Dict[str, Any]] = field(default_factory=list)
    # Example: [{
    #     'referenced_file': 'models/User.cs',
    #     'referenced_symbols': ['User', 'UserRole'],
    #     'reference_type': 'type_usage'
    # }]
```

### Semantic Relationships

```python
@dataclass
class SemanticMetadata:
    business_domain: str = ''  # 'authentication', 'data_access', 'ui_component'
    architectural_layer: str = ''  # 'presentation', 'business', 'data'
    
    design_patterns: List[str] = field(default_factory=list)
    # ['repository', 'factory', 'singleton', 'observer']
    
    code_smells: List[str] = field(default_factory=list)
    # ['long_method', 'large_class', 'duplicate_code']
    
    security_concerns: List[str] = field(default_factory=list)
    # ['sql_injection_risk', 'xss_vulnerability', 'hardcoded_credentials']
    
    performance_indicators: List[str] = field(default_factory=list)
    # ['database_query', 'file_io', 'network_call', 'cpu_intensive']
```

## Quality Metrics

### Code Quality Indicators

```python
@dataclass
class QualityMetrics:
    cyclomatic_complexity: int = 0
    cognitive_complexity: int = 0
    lines_of_code: int = 0
    lines_of_comments: int = 0
    
    maintainability_index: float = 0.0  # 0-100 scale
    technical_debt_ratio: float = 0.0   # 0-1 scale
    
    test_coverage_percentage: float = 0.0
    has_unit_tests: bool = False
    has_integration_tests: bool = False
    
    documentation_coverage: float = 0.0  # ratio of documented vs undocumented elements
    api_documentation_quality: float = 0.0  # quality of public API docs
```

## Storage and Indexing Strategy

### Vector Store Integration

```python
class EnhancedChunkDocument:
    def to_langchain_document(self) -> Document:
        """Convert to LangChain Document with rich metadata"""
        return Document(
            page_content=self.content,
            metadata={
                # Core metadata (always included)
                'file_path': self.metadata.file_path,
                'language': self.metadata.language,
                'chunk_type': self.metadata.chunk_type,
                'start_line': self.metadata.start_line,
                'end_line': self.metadata.end_line,
                
                # Searchable metadata (flattened for vector search)
                'function_names': '|'.join(self.metadata.function_signatures),
                'class_names': '|'.join(self.metadata.class_names),
                'imports': '|'.join(self.metadata.import_statements),
                'complexity_score': self.metadata.complexity_score,
                'framework_patterns': '|'.join(self.metadata.framework_patterns),
                
                # Full metadata (JSON serialized for detailed retrieval)
                'full_metadata': json.dumps(asdict(self.metadata))
            }
        )
```

### Search and Filtering

```python
class MetadataFilter:
    def filter_by_complexity(self, min_complexity: float, max_complexity: float):
        """Filter chunks by complexity score range"""
        
    def filter_by_language(self, languages: List[str]):
        """Filter chunks by programming language"""
        
    def filter_by_framework(self, frameworks: List[str]):
        """Filter chunks by framework patterns"""
        
    def filter_by_file_type(self, file_types: List[str]):
        """Filter chunks by file extension or type"""
        
    def filter_by_dependencies(self, dependencies: List[str]):
        """Filter chunks that depend on specific modules/libraries"""
```

## Migration Strategy

### Backward Compatibility

The enhanced metadata schema is designed to be backward compatible:

1. **Core fields** match existing schema structure
2. **Optional fields** can be gradually populated
3. **Legacy chunks** continue to work with basic metadata
4. **Incremental enhancement** allows gradual migration

### Implementation Phases

1. **Phase 1**: Implement core enhanced metadata structure
2. **Phase 2**: Add language-specific metadata extensions
3. **Phase 3**: Implement relationship and dependency tracking
4. **Phase 4**: Add quality metrics and semantic analysis
5. **Phase 5**: Full migration with comprehensive metadata

---

*This metadata schema provides the foundation for significantly improved RAG retrieval and generation capabilities while maintaining flexibility for future enhancements.*
