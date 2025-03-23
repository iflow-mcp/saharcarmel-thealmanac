"""MCP tools for documentation retrieval."""
import asyncio
import json
import logging
from typing import Dict, List, Optional, Union, Any

from almanac.crawler.adapter import DocumentationCrawler
from almanac.search.text_search import DocumentationSearch
from almanac.storage.filesystem import DocumentationStorage

logger = logging.getLogger(__name__)


class MCPToolDefinition:
    """MCP tool definition base class."""
    
    def __init__(self, name: str, description: str):
        """
        Initialize the MCP tool definition.
        
        Args:
            name (str): Tool name
            description (str): Tool description
        """
        self.name = name
        self.description = description
    
    def get_definition(self) -> Dict[str, Any]:
        """
        Get the MCP tool definition.
        
        Returns:
            Dict[str, Any]: Tool definition in MCP format
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.get_parameters(),
        }
    
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the tool parameters.
        
        Returns:
            Dict[str, Any]: Tool parameters in MCP format
        """
        raise NotImplementedError("Subclasses must implement get_parameters()")
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool.
        
        Args:
            params (Dict[str, Any]): Tool parameters
            
        Returns:
            Dict[str, Any]: Tool execution result
        """
        raise NotImplementedError("Subclasses must implement execute()")


class SearchDocumentationTool(MCPToolDefinition):
    """MCP tool for searching documentation."""
    
    def __init__(self, docs_dir: str = "docs"):
        """
        Initialize the search documentation tool.
        
        Args:
            docs_dir (str): Documentation directory
        """
        super().__init__(
            name="search_documentation",
            description="Search documentation for information related to a specific topic"
        )
        self.storage = DocumentationStorage(docs_dir=docs_dir)
        self.search = DocumentationSearch(storage=self.storage)
    
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the tool parameters.
        
        Returns:
            Dict[str, Any]: Tool parameters in MCP format
        """
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string", 
                    "description": "The search query to find information in documentation"
                },
                "source_name": {
                    "type": "string",
                    "description": "The specific documentation source to search, or empty for all sources"
                },
                "max_results": {
                    "type": "integer", 
                    "description": "Maximum number of results to return"
                }
            },
            "required": ["query"]
        }
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool.
        
        Args:
            params (Dict[str, Any]): Tool parameters
            
        Returns:
            Dict[str, Any]: Tool execution result
        """
        query = params.get("query")
        source_name = params.get("source_name")
        max_results = params.get("max_results", 5)
        
        if not query:
            return {"error": "No query provided"}
        
        # Perform search
        results = self.search.basic_search(
            query, source_name, context_lines=3, max_results=max_results
        )
        
        # Format results
        formatted_results = []
        for source, source_results in results.items():
            for result in source_results:
                formatted_results.append({
                    "source": source,
                    "document": result["document"],
                    "heading": result["heading"],
                    "content": result["context"],
                })
        
        return {
            "results": formatted_results,
            "count": len(formatted_results),
            "message": f"Found {len(formatted_results)} results for '{query}'"
        }


class GetDocumentationTool(MCPToolDefinition):
    """MCP tool for retrieving specific documentation."""
    
    def __init__(self, docs_dir: str = "docs"):
        """
        Initialize the get documentation tool.
        
        Args:
            docs_dir (str): Documentation directory
        """
        super().__init__(
            name="get_documentation",
            description="Retrieve specific documentation by source, document, and optionally heading"
        )
        self.storage = DocumentationStorage(docs_dir=docs_dir)
        self.search = DocumentationSearch(storage=self.storage)
    
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the tool parameters.
        
        Returns:
            Dict[str, Any]: Tool parameters in MCP format
        """
        return {
            "type": "object",
            "properties": {
                "source_name": {
                    "type": "string", 
                    "description": "The documentation source name"
                },
                "document_name": {
                    "type": "string",
                    "description": "The document name (e.g., 'index.md')"
                },
                "heading": {
                    "type": "string", 
                    "description": "Optional heading to retrieve a specific section"
                }
            },
            "required": ["source_name", "document_name"]
        }
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool.
        
        Args:
            params (Dict[str, Any]): Tool parameters
            
        Returns:
            Dict[str, Any]: Tool execution result
        """
        source_name = params.get("source_name")
        document_name = params.get("document_name")
        heading = params.get("heading")
        
        if not source_name or not document_name:
            return {"error": "Source name and document name are required"}
        
        if heading:
            # Get specific section
            content = self.search.get_section_by_heading(
                source_name, document_name, heading
            )
            if not content:
                return {
                    "error": f"Heading '{heading}' not found in {source_name}/{document_name}"
                }
        else:
            # Get full document
            content = self.storage.get_document(source_name, document_name)
            if not content:
                return {
                    "error": f"Document {source_name}/{document_name} not found"
                }
        
        return {
            "source": source_name,
            "document": document_name,
            "heading": heading if heading else None,
            "content": content,
        }


class DownloadDocumentationTool(MCPToolDefinition):
    """MCP tool for downloading documentation."""
    
    def __init__(self, docs_dir: str = "docs"):
        """
        Initialize the download documentation tool.
        
        Args:
            docs_dir (str): Documentation directory
        """
        super().__init__(
            name="download_documentation",
            description="Download documentation for a specific source or URL"
        )
        self.crawler = DocumentationCrawler(docs_dir=docs_dir)
    
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the tool parameters.
        
        Returns:
            Dict[str, Any]: Tool parameters in MCP format
        """
        return {
            "type": "object",
            "properties": {
                "source_name": {
                    "type": "string", 
                    "description": "Name of the documentation source to download"
                },
                "url": {
                    "type": "string",
                    "description": "URL of documentation to download (only used if source_name doesn't exist)"
                }
            },
            "required": ["source_name"]
        }
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool.
        
        Args:
            params (Dict[str, Any]): Tool parameters
            
        Returns:
            Dict[str, Any]: Tool execution result
        """
        source_name = params.get("source_name")
        url = params.get("url")
        
        if not source_name:
            return {"error": "Source name is required"}
        
        # Check if source exists
        source = self.crawler.get_source(source_name)
        if not source and not url:
            return {
                "error": f"Documentation source '{source_name}' not found and no URL provided"
            }
        
        # Add source if it doesn't exist
        if not source and url:
            self.crawler.add_source(source_name, url)
        
        # Download documentation
        try:
            output_dir = await self.crawler.download_documentation(source_name)
            if not output_dir:
                return {"error": f"Failed to download documentation for {source_name}"}
            
            return {
                "success": True,
                "source": source_name,
                "message": f"Successfully downloaded documentation for {source_name}",
                "path": str(output_dir)
            }
        except Exception as e:
            logger.error(f"Error downloading documentation: {str(e)}")
            return {
                "error": f"Error downloading documentation: {str(e)}"
            }


class ListDocumentationTool(MCPToolDefinition):
    """MCP tool for listing available documentation."""
    
    def __init__(self, docs_dir: str = "docs"):
        """
        Initialize the list documentation tool.
        
        Args:
            docs_dir (str): Documentation directory
        """
        super().__init__(
            name="list_documentation",
            description="List available documentation sources and documents"
        )
        self.storage = DocumentationStorage(docs_dir=docs_dir)
        self.crawler = DocumentationCrawler(docs_dir=docs_dir)
    
    def get_parameters(self) -> Dict[str, Any]:
        """
        Get the tool parameters.
        
        Returns:
            Dict[str, Any]: Tool parameters in MCP format
        """
        return {
            "type": "object",
            "properties": {
                "source_name": {
                    "type": "string", 
                    "description": "Optional source name to list documents for a specific source"
                }
            }
        }
    
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool.
        
        Args:
            params (Dict[str, Any]): Tool parameters
            
        Returns:
            Dict[str, Any]: Tool execution result
        """
        source_name = params.get("source_name")
        
        if source_name:
            # List documents for a specific source
            if not self.storage.source_exists(source_name):
                return {"error": f"Documentation source '{source_name}' not found"}
            
            documents = self.storage.list_documents(source_name)
            return {
                "source": source_name,
                "documents": [doc.name for doc in documents],
                "count": len(documents)
            }
        else:
            # List all sources
            sources = self.crawler.get_sources()
            available_sources = self.storage.list_sources()
            
            result = {
                "sources": [],
                "count": len(sources)
            }
            
            for name, source in sources.items():
                result["sources"].append({
                    "name": name,
                    "url": source.get("url"),
                    "downloaded": name in available_sources
                })
            
            return result


# MCP server helper functions
def get_all_tools(docs_dir: str = "docs") -> List[MCPToolDefinition]:
    """
    Get all MCP tools.
    
    Args:
        docs_dir (str): Documentation directory
        
    Returns:
        List[MCPToolDefinition]: List of MCP tool definitions
    """
    return [
        SearchDocumentationTool(docs_dir),
        GetDocumentationTool(docs_dir),
        DownloadDocumentationTool(docs_dir),
        ListDocumentationTool(docs_dir)
    ]

def get_tools_definition(docs_dir: str = "docs") -> Dict[str, Any]:
    """
    Get MCP tools definition.
    
    Args:
        docs_dir (str): Documentation directory
        
    Returns:
        Dict[str, Any]: MCP tools definition
    """
    tools = get_all_tools(docs_dir)
    return {
        "tools": [tool.get_definition() for tool in tools]
    }

async def execute_tool(
    tool_name: str, params: Dict[str, Any], docs_dir: str = "docs"
) -> Dict[str, Any]:
    """
    Execute an MCP tool.
    
    Args:
        tool_name (str): Tool name
        params (Dict[str, Any]): Tool parameters
        docs_dir (str): Documentation directory
        
    Returns:
        Dict[str, Any]: Tool execution result
    """
    tools = get_all_tools(docs_dir)
    for tool in tools:
        if tool.name == tool_name:
            try:
                return await tool.execute(params)
            except Exception as e:
                logger.error(f"Error executing tool {tool_name}: {str(e)}")
                return {"error": f"Error executing tool: {str(e)}"}
    
    return {"error": f"Tool '{tool_name}' not found"}