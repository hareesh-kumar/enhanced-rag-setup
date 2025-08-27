# RAG Legacy Technology Support Strategy

## Overview

This document outlines the comprehensive strategy for adding support for legacy technologies in the RAG system, specifically focusing on ASP.NET Web Forms and Classic ASP. These technologies are prevalent in enterprise environments and require specialized parsing and chunking approaches.

## ASP.NET Web Forms Support

### File Types and Architecture

**Primary File Types:**
- `.aspx` - Web Forms pages (markup + server controls)
- `.aspx.cs` / `.aspx.vb` - Code-behind files
- `.ascx` - User controls
- `.master` - Master pages
- `.sitemap` - Site navigation structure

**Architecture Patterns:**
- Page lifecycle model
- Server control hierarchy
- ViewState management
- Postback event handling
- Master page inheritance

### Parsing Strategy

#### ASPX File Parsing

```python
class AspxParser:
    def parse_aspx_file(self, content: str, file_path: str) -> List[Dict]:
        """Parse ASPX file into semantic chunks"""
        
        # 1. Extract page directives
        page_directives = self._extract_page_directives(content)
        
        # 2. Separate markup from server-side code blocks
        markup_sections, code_blocks = self._separate_markup_and_code(content)
        
        # 3. Parse server control hierarchy
        control_hierarchy = self._parse_server_controls(markup_sections)
        
        # 4. Extract data binding expressions
        databinding_expressions = self._extract_databinding(content)
        
        # 5. Create semantic chunks
        chunks = []
        
        # Page directive chunk
        if page_directives:
            chunks.append(self._create_directive_chunk(page_directives, file_path))
        
        # Server control chunks (grouped by logical sections)
        for control_group in self._group_related_controls(control_hierarchy):
            chunks.append(self._create_control_chunk(control_group, file_path))
        
        # Code block chunks
        for code_block in code_blocks:
            chunks.append(self._create_code_block_chunk(code_block, file_path))
        
        return chunks
    
    def _extract_page_directives(self, content: str) -> Dict[str, str]:
        """Extract page directives like <%@ Page %>, <%@ Control %>"""
        directive_pattern = r'<%@\s*(\w+)\s+([^%>]+)%>'
        directives = {}
        
        for match in re.finditer(directive_pattern, content, re.IGNORECASE):
            directive_type = match.group(1)
            attributes = self._parse_directive_attributes(match.group(2))
            directives[directive_type] = attributes
        
        return directives
    
    def _parse_server_controls(self, markup: str) -> List[Dict]:
        """Parse server controls and their hierarchy"""
        # Parse ASP.NET server controls like <asp:GridView>, <asp:Button>
        control_pattern = r'<(asp:\w+|server\s+control)[^>]*(?:/>|>.*?</\1>)'
        controls = []
        
        for match in re.finditer(control_pattern, markup, re.DOTALL | re.IGNORECASE):
            control_info = self._extract_control_info(match.group(0))
            controls.append(control_info)
        
        return controls
```

#### Code-Behind File Parsing

```python
class CodeBehindParser:
    def parse_codebehind_file(self, content: str, file_path: str) -> List[Dict]:
        """Parse code-behind file with ASP.NET-specific patterns"""
        
        # Use existing C# parser as base
        base_chunks = self.csharp_parser.parse_file(file_path, content)
        
        # Enhance with ASP.NET-specific metadata
        enhanced_chunks = []
        for chunk in base_chunks:
            aspnet_metadata = self._extract_aspnet_metadata(chunk['content'])
            chunk['metadata']['aspnet_metadata'] = aspnet_metadata
            enhanced_chunks.append(chunk)
        
        return enhanced_chunks
    
    def _extract_aspnet_metadata(self, code_content: str) -> Dict:
        """Extract ASP.NET-specific patterns from code"""
        metadata = {
            'page_lifecycle_methods': [],
            'event_handlers': [],
            'server_control_references': [],
            'viewstate_usage': False,
            'postback_handling': False
        }
        
        # Detect page lifecycle methods
        lifecycle_methods = [
            'Page_Load', 'Page_Init', 'Page_PreInit', 'Page_PreLoad',
            'Page_LoadComplete', 'Page_PreRender', 'Page_Unload'
        ]
        
        for method in lifecycle_methods:
            if re.search(rf'\b{method}\b', code_content):
                metadata['page_lifecycle_methods'].append(method)
        
        # Detect event handlers (Button1_Click pattern)
        event_handler_pattern = r'(\w+)_(Click|SelectedIndexChanged|TextChanged|CheckedChanged)\s*\('
        handlers = re.findall(event_handler_pattern, code_content)
        metadata['event_handlers'] = [f"{control}_{event}" for control, event in handlers]
        
        # Detect ViewState usage
        if 'ViewState[' in code_content or 'ViewState.Add' in code_content:
            metadata['viewstate_usage'] = True
        
        # Detect postback handling
        if 'Page.IsPostBack' in code_content or '__doPostBack' in code_content:
            metadata['postback_handling'] = True
        
        return metadata
```

### Cross-Reference Chunking

```python
class AspNetCrossReferenceChunker:
    def create_linked_chunks(self, aspx_file: str, codebehind_file: str) -> List[Dict]:
        """Create chunks that link ASPX markup with code-behind"""
        
        aspx_chunks = self.aspx_parser.parse_aspx_file(aspx_file, 'page.aspx')
        codebehind_chunks = self.codebehind_parser.parse_codebehind_file(codebehind_file, 'page.aspx.cs')
        
        # Create cross-reference mapping
        control_to_handler_map = self._map_controls_to_handlers(aspx_chunks, codebehind_chunks)
        
        # Create combined chunks
        combined_chunks = []
        
        for aspx_chunk in aspx_chunks:
            if aspx_chunk['chunk_type'] == 'server_controls':
                # Find related code-behind chunks
                related_handlers = self._find_related_handlers(aspx_chunk, control_to_handler_map)
                
                if related_handlers:
                    # Create combined chunk with both markup and code
                    combined_chunk = {
                        'content': self._combine_markup_and_code(aspx_chunk, related_handlers),
                        'file_path': f"{aspx_chunk['file_path']} + {codebehind_chunks[0]['file_path']}",
                        'language': 'aspnet_webforms',
                        'chunk_type': 'linked_markup_code',
                        'metadata': {
                            'aspx_metadata': aspx_chunk['metadata'],
                            'codebehind_metadata': [h['metadata'] for h in related_handlers],
                            'cross_references': control_to_handler_map
                        }
                    }
                    combined_chunks.append(combined_chunk)
        
        return combined_chunks
```

## Classic ASP Support

### File Architecture

**File Types:**
- `.asp` - Classic ASP pages with mixed HTML and server-side script
- `.inc` - Include files (common functions, database connections)

**Script Languages:**
- VBScript (most common)
- JScript (JavaScript server-side)

### Parsing Strategy

```python
class ClassicAspParser:
    def parse_asp_file(self, content: str, file_path: str) -> List[Dict]:
        """Parse Classic ASP file with mixed HTML and server-side script"""
        
        # 1. Separate HTML from server-side script blocks
        html_sections, script_blocks = self._separate_html_and_script(content)
        
        # 2. Parse include directives
        includes = self._extract_includes(content)
        
        # 3. Parse server-side script blocks
        parsed_scripts = []
        for script_block in script_blocks:
            parsed_script = self._parse_script_block(script_block)
            parsed_scripts.append(parsed_script)
        
        # 4. Create semantic chunks
        chunks = []
        
        # Include directives chunk
        if includes:
            chunks.append(self._create_includes_chunk(includes, file_path))
        
        # HTML sections with embedded script
        for html_section in html_sections:
            if self._has_significant_content(html_section):
                chunks.append(self._create_html_chunk(html_section, file_path))
        
        # Server-side script chunks
        for script in parsed_scripts:
            chunks.append(self._create_script_chunk(script, file_path))
        
        return chunks
    
    def _separate_html_and_script(self, content: str) -> Tuple[List[str], List[Dict]]:
        """Separate HTML markup from server-side script blocks"""
        script_pattern = r'<%\s*(.*?)%>'
        html_sections = []
        script_blocks = []
        
        last_end = 0
        for match in re.finditer(script_pattern, content, re.DOTALL):
            # HTML section before script
            html_section = content[last_end:match.start()]
            if html_section.strip():
                html_sections.append(html_section)
            
            # Script block
            script_content = match.group(1)
            script_info = {
                'content': script_content,
                'start_pos': match.start(),
                'end_pos': match.end(),
                'type': self._detect_script_type(script_content)
            }
            script_blocks.append(script_info)
            
            last_end = match.end()
        
        # Final HTML section
        final_html = content[last_end:]
        if final_html.strip():
            html_sections.append(final_html)
        
        return html_sections, script_blocks
    
    def _parse_script_block(self, script_block: Dict) -> Dict:
        """Parse individual server-side script block"""
        content = script_block['content']
        script_type = script_block['type']
        
        metadata = {
            'script_language': 'VBScript' if script_type == 'vbscript' else 'JScript',
            'variables': self._extract_variables(content, script_type),
            'functions': self._extract_functions(content, script_type),
            'database_operations': self._detect_database_operations(content),
            'session_usage': self._detect_session_usage(content),
            'response_operations': self._detect_response_operations(content)
        }
        
        return {
            'content': content,
            'type': script_type,
            'metadata': metadata
        }
    
    def _extract_includes(self, content: str) -> List[str]:
        """Extract server-side include directives"""
        include_pattern = r'<!--\s*#include\s+(file|virtual)\s*=\s*["\']([^"\']+)["\']\s*-->'
        includes = []
        
        for match in re.finditer(include_pattern, content, re.IGNORECASE):
            include_type = match.group(1)
            include_path = match.group(2)
            includes.append({
                'type': include_type,
                'path': include_path
            })
        
        return includes
```

### Database Connection Patterns

```python
class AspDatabasePatternDetector:
    def detect_database_patterns(self, script_content: str) -> Dict:
        """Detect Classic ASP database connection patterns"""
        patterns = {
            'connection_objects': [],
            'recordset_objects': [],
            'sql_queries': [],
            'connection_strings': []
        }
        
        # ADODB.Connection patterns
        conn_pattern = r'(?:Set\s+)?(\w+)\s*=\s*(?:Server\.)?CreateObject\s*\(\s*["\']ADODB\.Connection["\']\s*\)'
        patterns['connection_objects'] = re.findall(conn_pattern, script_content, re.IGNORECASE)
        
        # ADODB.Recordset patterns
        rs_pattern = r'(?:Set\s+)?(\w+)\s*=\s*(?:Server\.)?CreateObject\s*\(\s*["\']ADODB\.Recordset["\']\s*\)'
        patterns['recordset_objects'] = re.findall(rs_pattern, script_content, re.IGNORECASE)
        
        # SQL query patterns
        sql_pattern = r'["\'](?:SELECT|INSERT|UPDATE|DELETE).*?["\']'
        patterns['sql_queries'] = re.findall(sql_pattern, script_content, re.IGNORECASE | re.DOTALL)
        
        # Connection string patterns
        conn_str_pattern = r'["\'](?:Provider=|Data Source=|Server=).*?["\']'
        patterns['connection_strings'] = re.findall(conn_str_pattern, script_content, re.IGNORECASE)
        
        return patterns
```

## Mixed Markup and Code-Behind Patterns

### Server Control Event Mapping

```python
class ServerControlEventMapper:
    def map_controls_to_events(self, aspx_content: str, codebehind_content: str) -> Dict:
        """Map server controls to their event handlers"""
        
        # Extract server controls with IDs
        controls = self._extract_controls_with_ids(aspx_content)
        
        # Extract event handler methods
        event_handlers = self._extract_event_handlers(codebehind_content)
        
        # Create mapping
        control_event_map = {}
        for control in controls:
            control_id = control['id']
            control_type = control['type']
            
            # Find matching event handlers
            matching_handlers = []
            for handler in event_handlers:
                if handler['method_name'].startswith(f"{control_id}_"):
                    matching_handlers.append(handler)
            
            if matching_handlers:
                control_event_map[control_id] = {
                    'control_info': control,
                    'event_handlers': matching_handlers
                }
        
        return control_event_map
    
    def _extract_controls_with_ids(self, aspx_content: str) -> List[Dict]:
        """Extract server controls that have ID attributes"""
        control_pattern = r'<(asp:\w+)[^>]*\sid\s*=\s*["\']([^"\']+)["\'][^>]*(?:/>|>)'
        controls = []
        
        for match in re.finditer(control_pattern, aspx_content, re.IGNORECASE):
            control_type = match.group(1)
            control_id = match.group(2)
            
            # Extract additional attributes
            attributes = self._parse_control_attributes(match.group(0))
            
            controls.append({
                'type': control_type,
                'id': control_id,
                'attributes': attributes
            })
        
        return controls
```

## Implementation Priority

### Phase 1: Basic ASP.NET Web Forms Support
1. ASPX file parsing with server control extraction
2. Code-behind file parsing with ASP.NET pattern detection
3. Basic cross-reference mapping between markup and code

### Phase 2: Advanced ASP.NET Features
1. Master page relationship tracking
2. User control parsing and integration
3. ViewState and postback event analysis
4. Data binding expression parsing

### Phase 3: Classic ASP Support
1. Mixed HTML/script separation
2. VBScript and JScript parsing
3. Include file dependency tracking
4. Database connection pattern detection

### Phase 4: Integration and Optimization
1. Cross-technology relationship mapping
2. Performance optimization for large legacy codebases
3. Migration path detection (Classic ASP to ASP.NET)
4. Security vulnerability pattern detection

## Testing Strategy

### Test Data Requirements
- Sample ASP.NET Web Forms applications
- Classic ASP applications with various patterns
- Mixed technology codebases
- Large enterprise legacy applications

### Validation Metrics
- Parsing accuracy for different file types
- Cross-reference mapping correctness
- Chunk quality and semantic coherence
- Performance on large legacy codebases

---

*This strategy provides comprehensive support for legacy technologies while maintaining the flexibility to extend to other legacy platforms in the future.*
