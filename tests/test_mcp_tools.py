"""Tests for the MCP tools."""
import asyncio
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from almanac.mcp.tools import (
    SearchDocumentationTool,
    GetDocumentationTool,
    ListDocumentationTool,
    get_tools_definition
)
from almanac.crawler.adapter import DocumentationCrawler
from almanac.storage.filesystem import DocumentationStorage


@pytest.fixture
def temp_docs_dir():
    """Create a temporary docs directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def sample_docs(temp_docs_dir):
    """Create sample documentation for testing."""
    # Create source directory
    source_dir = Path(temp_docs_dir) / "python"
    source_dir.mkdir(parents=True, exist_ok=True)
    
    # Create sample documents
    doc1 = source_dir / "index.md"
    doc1.write_text("""# Python Documentation
    
This is a sample document for testing.

## Functions

Python has many built-in functions like `print()` and `len()`.

## Classes

Python supports object-oriented programming.
""")
    
    doc2 = source_dir / "tutorial.md"
    doc2.write_text("""# Python Tutorial
    
This is a tutorial for Python.

## Getting Started

First, install Python from python.org.

## Basic Syntax

Python uses indentation for blocks.
""")
    
    # Create sources.yaml
    crawler = DocumentationCrawler(docs_dir=temp_docs_dir)
    crawler.add_source("python", "https://docs.python.org/")
    
    return temp_docs_dir


def test_get_tools_definition(temp_docs_dir):
    """Test getting tools definition."""
    tools_def = get_tools_definition(temp_docs_dir)
    assert "tools" in tools_def
    assert len(tools_def["tools"]) == 4  # Should have 4 tools
    
    tool_names = [tool["name"] for tool in tools_def["tools"]]
    assert "search_documentation" in tool_names
    assert "get_documentation" in tool_names
    assert "download_documentation" in tool_names
    assert "list_documentation" in tool_names


@pytest.mark.asyncio
async def test_search_documentation_tool(sample_docs):
    """Test search documentation tool."""
    search_tool = SearchDocumentationTool(docs_dir=sample_docs)
    
    # Test valid search
    result = await search_tool.execute({"query": "functions"})
    assert "results" in result
    assert len(result["results"]) > 0
    assert "count" in result
    assert "message" in result
    
    # Test search with source name
    result = await search_tool.execute({
        "query": "functions",
        "source_name": "python"
    })
    assert "results" in result
    assert len(result["results"]) > 0
    
    # Test search with max results
    result = await search_tool.execute({
        "query": "Python",
        "max_results": 1
    })
    assert "results" in result
    assert len(result["results"]) <= 1


@pytest.mark.asyncio
async def test_get_documentation_tool(sample_docs):
    """Test get documentation tool."""
    get_tool = GetDocumentationTool(docs_dir=sample_docs)
    
    # Test getting full document
    result = await get_tool.execute({
        "source_name": "python",
        "document_name": "index.md"
    })
    assert "content" in result
    assert "# Python Documentation" in result["content"]
    
    # Test getting section by heading
    result = await get_tool.execute({
        "source_name": "python",
        "document_name": "index.md",
        "heading": "Functions"
    })
    assert "content" in result
    assert "Python has many built-in functions" in result["content"]
    
    # Test non-existent document
    result = await get_tool.execute({
        "source_name": "python",
        "document_name": "nonexistent.md"
    })
    assert "error" in result


@pytest.mark.asyncio
async def test_list_documentation_tool(sample_docs):
    """Test list documentation tool."""
    list_tool = ListDocumentationTool(docs_dir=sample_docs)
    
    # Test listing all sources
    result = await list_tool.execute({})
    assert "sources" in result
    assert len(result["sources"]) > 0
    assert "count" in result
    
    # Test listing documents for a specific source
    result = await list_tool.execute({"source_name": "python"})
    assert "documents" in result
    assert len(result["documents"]) == 2
    assert "index.md" in result["documents"]
    assert "tutorial.md" in result["documents"]
    
    # Test non-existent source
    result = await list_tool.execute({"source_name": "nonexistent"})
    assert "error" in result