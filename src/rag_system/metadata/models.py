"""
Enhanced metadata models for the RAG system.
Implements the comprehensive metadata schema for code analysis.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Union
from datetime import datetime
from enum import Enum


class ChunkType(str, Enum):
    """Types of code chunks."""
    CODE = "code"
    MARKUP = "markup"
    CONFIG = "config"
    DOCUMENTATION = "documentation"
    LINKED_MARKUP_CODE = "linked_markup_code"


class ComplexityLevel(str, Enum):
    """Complexity levels for code chunks."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class FrameworkPattern(str, Enum):
    """Common framework patterns."""
    MVC_CONTROLLER = "mvc_controller"
    REACT_COMPONENT = "react_component"
    VUE_COMPONENT = "vue_component"
    ANGULAR_COMPONENT = "angular_component"
    REPOSITORY_PATTERN = "repository_pattern"
    FACTORY_PATTERN = "factory_pattern"
    SINGLETON_PATTERN = "singleton_pattern"
    OBSERVER_PATTERN = "observer_pattern"
    STRATEGY_PATTERN = "strategy_pattern"
    ADAPTER_PATTERN = "adapter_pattern"


class DesignPattern(str, Enum):
    """Common design patterns."""
    REPOSITORY = "repository"
    FACTORY = "factory"
    SINGLETON = "singleton"
    OBSERVER = "observer"
    STRATEGY = "strategy"
    ADAPTER = "adapter"
    DECORATOR = "decorator"
    COMMAND = "command"
    TEMPLATE_METHOD = "template_method"
    CHAIN_OF_RESPONSIBILITY = "chain_of_responsibility"


class CodeSmell(str, Enum):
    """Common code smells."""
    LONG_METHOD = "long_method"
    LARGE_CLASS = "large_class"
    DUPLICATE_CODE = "duplicate_code"
    DEAD_CODE = "dead_code"
    COMPLEX_CONDITIONAL = "complex_conditional"
    DATA_CLASS = "data_class"
    FEATURE_ENVY = "feature_envy"
    PRIMITIVE_OBSESSION = "primitive_obsession"
    SWITCH_STATEMENTS = "switch_statements"
    TEMPORARY_FIELD = "temporary_field"


class SecurityConcern(str, Enum):
    """Security concerns in code."""
    SQL_INJECTION_RISK = "sql_injection_risk"
    XSS_VULNERABILITY = "xss_vulnerability"
    HARDCODED_CREDENTIALS = "hardcoded_credentials"
    INSECURE_DESERIALIZATION = "insecure_deserialization"
    PATH_TRAVERSAL = "path_traversal"
    COMMAND_INJECTION = "command_injection"
    INSECURE_DEPENDENCIES = "insecure_dependencies"
    WEAK_ENCRYPTION = "weak_encryption"
    MISSING_AUTHENTICATION = "missing_authentication"
    INSECURE_DEFAULT_CONFIG = "insecure_default_config"


class PerformanceIndicator(str, Enum):
    """Performance indicators in code."""
    DATABASE_QUERY = "database_query"
    FILE_IO = "file_io"
    NETWORK_CALL = "network_call"
    CPU_INTENSIVE = "cpu_intensive"
    MEMORY_INTENSIVE = "memory_intensive"
    LOOP_OPERATION = "loop_operation"
    RECURSIVE_CALL = "recursive_call"
    SYNCHRONOUS_OPERATION = "synchronous_operation"
    BLOCKING_OPERATION = "blocking_operation"
    RESOURCE_LEAK = "resource_leak"


@dataclass
class PositionInfo:
    """Position tracking information."""
    start_line: int
    end_line: int
    start_char: int
    end_char: int
    
    def __post_init__(self):
        """Validate position information."""
        if self.start_line < 0 or self.end_line < 0:
            raise ValueError("Line numbers must be non-negative")
        if self.start_char < 0 or self.end_char < 0:
            raise ValueError("Character positions must be non-negative")
        if self.start_line > self.end_line:
            raise ValueError("Start line must be <= end line")
        if self.start_char > self.end_char:
            raise ValueError("Start character must be <= end character")


@dataclass
class FunctionSignature:
    """Function signature information."""
    name: str
    parameters: List[str] = field(default_factory=list)
    return_type: Optional[str] = None
    decorators: List[str] = field(default_factory=list)
    docstring: Optional[str] = None
    access_modifier: Optional[str] = None
    is_static: bool = False
    is_abstract: bool = False
    is_virtual: bool = False


@dataclass
class ClassDefinition:
    """Class definition information."""
    name: str
    base_classes: List[str] = field(default_factory=list)
    interfaces: List[str] = field(default_factory=list)
    methods: List[FunctionSignature] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    decorators: List[str] = field(default_factory=list)
    access_modifier: Optional[str] = None
    is_abstract: bool = False
    is_final: bool = False
    is_sealed: bool = False


@dataclass
class ImportStatement:
    """Import statement information."""
    module: str
    imports: List[str] = field(default_factory=list)
    import_type: str = "named"  # named, from, wildcard
    alias: Optional[str] = None
    is_relative: bool = False


@dataclass
class VariableDeclaration:
    """Variable declaration information."""
    name: str
    type: Optional[str] = None
    value: Optional[str] = None
    is_constant: bool = False
    access_modifier: Optional[str] = None
    scope: str = "local"  # local, instance, class, global


@dataclass
class DependencyMetadata:
    """Dependency relationship information."""
    import_dependencies: List[Dict[str, str]] = field(default_factory=list)
    inheritance_chain: List[str] = field(default_factory=list)
    interface_implementations: List[str] = field(default_factory=list)
    composition_relationships: List[Dict[str, str]] = field(default_factory=list)
    cross_file_references: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class SemanticMetadata:
    """Semantic analysis information."""
    business_domain: str = ""
    architectural_layer: str = ""  # presentation, business, data
    design_patterns: List[DesignPattern] = field(default_factory=list)
    code_smells: List[CodeSmell] = field(default_factory=list)
    security_concerns: List[SecurityConcern] = field(default_factory=list)
    performance_indicators: List[PerformanceIndicator] = field(default_factory=list)


@dataclass
class QualityMetrics:
    """Code quality metrics."""
    cyclomatic_complexity: int = 0
    cognitive_complexity: int = 0
    lines_of_code: int = 0
    lines_of_comments: int = 0
    maintainability_index: float = 0.0
    technical_debt_ratio: float = 0.0
    test_coverage_percentage: float = 0.0
    has_unit_tests: bool = False
    has_integration_tests: bool = False
    documentation_coverage: float = 0.0
    api_documentation_quality: float = 0.0


@dataclass
class AspNetMetadata:
    """ASP.NET Web Forms specific metadata."""
    page_directive: Dict[str, str] = field(default_factory=dict)
    server_controls: List[Dict[str, Any]] = field(default_factory=list)
    viewstate_usage: bool = False
    postback_controls: List[str] = field(default_factory=list)
    validation_controls: List[Dict[str, str]] = field(default_factory=list)
    data_sources: List[Dict[str, str]] = field(default_factory=list)
    event_handlers: List[Dict[str, str]] = field(default_factory=list)
    page_lifecycle_methods: List[str] = field(default_factory=list)


@dataclass
class ClassicAspMetadata:
    """Classic ASP specific metadata."""
    script_language: str = "VBScript"  # VBScript or JScript
    include_files: List[str] = field(default_factory=list)
    session_variables: List[str] = field(default_factory=list)
    application_variables: List[str] = field(default_factory=list)
    database_connections: List[Dict[str, str]] = field(default_factory=list)
    com_objects: List[Dict[str, str]] = field(default_factory=list)
    server_side_blocks: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class ReactMetadata:
    """React specific metadata."""
    component_type: str = "functional"  # functional or class
    hooks_used: List[str] = field(default_factory=list)
    props_interface: Dict[str, str] = field(default_factory=dict)
    state_variables: List[str] = field(default_factory=list)
    lifecycle_methods: List[str] = field(default_factory=list)
    jsx_elements: List[str] = field(default_factory=list)


@dataclass
class DotNetMetadata:
    """Modern .NET specific metadata."""
    namespace: str = ""
    class_type: str = ""  # class, interface, struct, enum
    access_modifiers: List[str] = field(default_factory=list)
    inheritance: List[str] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    using_statements: List[str] = field(default_factory=list)


@dataclass
class EnhancedChunkMetadata:
    """Enhanced metadata for code chunks."""
    # Core identification
    file_path: str
    language: str
    chunk_index: int
    chunk_type: ChunkType
    
    # Position tracking
    position: PositionInfo
    
    # Syntactic metadata
    ast_node_types: List[str] = field(default_factory=list)
    function_signatures: List[FunctionSignature] = field(default_factory=list)
    class_names: List[str] = field(default_factory=list)
    variable_declarations: List[VariableDeclaration] = field(default_factory=list)
    import_statements: List[ImportStatement] = field(default_factory=list)
    
    # Semantic metadata
    complexity_score: float = 0.0
    semantic_density: float = 0.0
    dependency_count: int = 0
    external_references: List[str] = field(default_factory=list)
    
    # Language-specific metadata
    framework_patterns: List[FrameworkPattern] = field(default_factory=list)
    design_patterns: List[DesignPattern] = field(default_factory=list)
    
    # Relationship metadata
    parent_chunks: List[str] = field(default_factory=list)
    child_chunks: List[str] = field(default_factory=list)
    sibling_chunks: List[str] = field(default_factory=list)
    
    # Quality metrics
    code_to_comment_ratio: float = 0.0
    test_coverage_indicators: List[str] = field(default_factory=list)
    documentation_quality: float = 0.0
    
    # Advanced metadata
    dependency_metadata: Optional[DependencyMetadata] = None
    semantic_metadata: Optional[SemanticMetadata] = None
    quality_metrics: Optional[QualityMetrics] = None
    
    # Legacy-specific metadata
    aspnet_metadata: Optional[AspNetMetadata] = None
    classic_asp_metadata: Optional[ClassicAspMetadata] = None
    
    # Modern framework metadata
    react_metadata: Optional[ReactMetadata] = None
    dotnet_metadata: Optional[DotNetMetadata] = None
    
    # Processing metadata
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    processing_duration: float = 0.0
    chunk_size_tokens: int = 0
    chunk_size_chars: int = 0
    
    def __post_init__(self):
        """Validate metadata after initialization."""
        if self.complexity_score < 0.0 or self.complexity_score > 1.0:
            raise ValueError("Complexity score must be between 0.0 and 1.0")
        if self.semantic_density < 0.0 or self.semantic_density > 1.0:
            raise ValueError("Semantic density must be between 0.0 and 1.0")
        if self.code_to_comment_ratio < 0.0:
            raise ValueError("Code to comment ratio must be non-negative")
        if self.documentation_quality < 0.0 or self.documentation_quality > 1.0:
            raise ValueError("Documentation quality must be between 0.0 and 1.0")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary for serialization."""
        return {
            'file_path': self.file_path,
            'language': self.language,
            'chunk_index': self.chunk_index,
            'chunk_type': self.chunk_type.value,
            'position': {
                'start_line': self.position.start_line,
                'end_line': self.position.end_line,
                'start_char': self.position.start_char,
                'end_char': self.position.end_char
            },
            'ast_node_types': self.ast_node_types,
            'function_signatures': [
                {
                    'name': fs.name,
                    'parameters': fs.parameters,
                    'return_type': fs.return_type,
                    'decorators': fs.decorators,
                    'docstring': fs.docstring,
                    'access_modifier': fs.access_modifier,
                    'is_static': fs.is_static,
                    'is_abstract': fs.is_abstract,
                    'is_virtual': fs.is_virtual
                }
                for fs in self.function_signatures
            ],
            'class_names': self.class_names,
            'variable_declarations': [
                {
                    'name': vd.name,
                    'type': vd.type,
                    'value': vd.value,
                    'is_constant': vd.is_constant,
                    'access_modifier': vd.access_modifier,
                    'scope': vd.scope
                }
                for vd in self.variable_declarations
            ],
            'import_statements': [
                {
                    'module': imp.module,
                    'imports': imp.imports,
                    'import_type': imp.import_type,
                    'alias': imp.alias,
                    'is_relative': imp.is_relative
                }
                for imp in self.import_statements
            ],
            'complexity_score': self.complexity_score,
            'semantic_density': self.semantic_density,
            'dependency_count': self.dependency_count,
            'external_references': self.external_references,
            'framework_patterns': [fp.value for fp in self.framework_patterns],
            'design_patterns': [dp.value for dp in self.design_patterns],
            'parent_chunks': self.parent_chunks,
            'child_chunks': self.child_chunks,
            'sibling_chunks': self.sibling_chunks,
            'code_to_comment_ratio': self.code_to_comment_ratio,
            'test_coverage_indicators': self.test_coverage_indicators,
            'documentation_quality': self.documentation_quality,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'processing_duration': self.processing_duration,
            'chunk_size_tokens': self.chunk_size_tokens,
            'chunk_size_chars': self.chunk_size_chars
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EnhancedChunkMetadata':
        """Create metadata from dictionary."""
        # Handle position info
        position_data = data.get('position', {})
        position = PositionInfo(
            start_line=position_data.get('start_line', 0),
            end_line=position_data.get('end_line', 0),
            start_char=position_data.get('start_char', 0),
            end_char=position_data.get('end_char', 0)
        )
        
        # Handle function signatures
        function_signatures = []
        for fs_data in data.get('function_signatures', []):
            fs = FunctionSignature(
                name=fs_data.get('name', ''),
                parameters=fs_data.get('parameters', []),
                return_type=fs_data.get('return_type'),
                decorators=fs_data.get('decorators', []),
                docstring=fs_data.get('docstring'),
                access_modifier=fs_data.get('access_modifier'),
                is_static=fs_data.get('is_static', False),
                is_abstract=fs_data.get('is_abstract', False),
                is_virtual=fs_data.get('is_virtual', False)
            )
            function_signatures.append(fs)
        
        # Handle variable declarations
        variable_declarations = []
        for vd_data in data.get('variable_declarations', []):
            vd = VariableDeclaration(
                name=vd_data.get('name', ''),
                type=vd_data.get('type'),
                value=vd_data.get('value'),
                is_constant=vd_data.get('is_constant', False),
                access_modifier=vd_data.get('access_modifier'),
                scope=vd_data.get('scope', 'local')
            )
            variable_declarations.append(vd)
        
        # Handle import statements
        import_statements = []
        for imp_data in data.get('import_statements', []):
            imp = ImportStatement(
                module=imp_data.get('module', ''),
                imports=imp_data.get('imports', []),
                import_type=imp_data.get('import_type', 'named'),
                alias=imp_data.get('alias'),
                is_relative=imp_data.get('is_relative', False)
            )
            import_statements.append(imp)
        
        return cls(
            file_path=data['file_path'],
            language=data['language'],
            chunk_index=data['chunk_index'],
            chunk_type=ChunkType(data['chunk_type']),
            position=position,
            ast_node_types=data.get('ast_node_types', []),
            function_signatures=function_signatures,
            class_names=data.get('class_names', []),
            variable_declarations=variable_declarations,
            import_statements=import_statements,
            complexity_score=data.get('complexity_score', 0.0),
            semantic_density=data.get('semantic_density', 0.0),
            dependency_count=data.get('dependency_count', 0),
            external_references=data.get('external_references', []),
            framework_patterns=[FrameworkPattern(fp) for fp in data.get('framework_patterns', [])],
            design_patterns=[DesignPattern(dp) for dp in data.get('design_patterns', [])],
            parent_chunks=data.get('parent_chunks', []),
            child_chunks=data.get('child_chunks', []),
            sibling_chunks=data.get('sibling_chunks', []),
            code_to_comment_ratio=data.get('code_to_comment_ratio', 0.0),
            test_coverage_indicators=data.get('test_coverage_indicators', []),
            documentation_quality=data.get('documentation_quality', 0.0),
            processing_duration=data.get('processing_duration', 0.0),
            chunk_size_tokens=data.get('chunk_size_tokens', 0),
            chunk_size_chars=data.get('chunk_size_chars', 0)
        )
