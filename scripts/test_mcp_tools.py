#!/usr/bin/env python3
"""Test script for MCP tools."""
import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from almanac.mcp.tools import (
    SearchDocumentationTool,
    GetDocumentationTool,
    DownloadDocumentationTool,
    ListDocumentationTool
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def test_search_documentation(docs_dir: str, query: str, source_name: str = None):
    """Test search documentation tool."""
    logger.info(f"Testing search documentation with query: {query}")
    
    tool = SearchDocumentationTool(docs_dir=docs_dir)
    params = {"query": query}
    
    if source_name:
        params["source_name"] = source_name
    
    result = await tool.execute(params)
    print(json.dumps(result, indent=2))


async def test_get_documentation(
    docs_dir: str, source_name: str, document_name: str, heading: str = None
):
    """Test get documentation tool."""
    logger.info(f"Testing get documentation for {source_name}/{document_name}")
    
    tool = GetDocumentationTool(docs_dir=docs_dir)
    params = {"source_name": source_name, "document_name": document_name}
    
    if heading:
        params["heading"] = heading
    
    result = await tool.execute(params)
    print(json.dumps(result, indent=2))


async def test_download_documentation(docs_dir: str, source_name: str, url: str = None):
    """Test download documentation tool."""
    logger.info(f"Testing download documentation for {source_name}")
    
    tool = DownloadDocumentationTool(docs_dir=docs_dir)
    params = {"source_name": source_name}
    
    if url:
        params["url"] = url
    
    result = await tool.execute(params)
    print(json.dumps(result, indent=2))


async def test_list_documentation(docs_dir: str, source_name: str = None):
    """Test list documentation tool."""
    logger.info("Testing list documentation")
    
    tool = ListDocumentationTool(docs_dir=docs_dir)
    params = {}
    
    if source_name:
        params["source_name"] = source_name
    
    result = await tool.execute(params)
    print(json.dumps(result, indent=2))


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Test MCP tools")
    parser.add_argument("--docs-dir", default="docs", help="Documentation directory")
    
    subparsers = parser.add_subparsers(dest="command", help="Tool to test")
    
    # Search documentation
    search_parser = subparsers.add_parser("search", help="Test search documentation tool")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--source", help="Source name")
    
    # Get documentation
    get_parser = subparsers.add_parser("get", help="Test get documentation tool")
    get_parser.add_argument("source", help="Source name")
    get_parser.add_argument("document", help="Document name")
    get_parser.add_argument("--heading", help="Heading to retrieve")
    
    # Download documentation
    download_parser = subparsers.add_parser("download", help="Test download documentation tool")
    download_parser.add_argument("source", help="Source name")
    download_parser.add_argument("--url", help="URL to download from")
    
    # List documentation
    list_parser = subparsers.add_parser("list", help="Test list documentation tool")
    list_parser.add_argument("--source", help="Source name")
    
    args = parser.parse_args()
    
    if args.command == "search":
        asyncio.run(test_search_documentation(args.docs_dir, args.query, args.source))
    elif args.command == "get":
        asyncio.run(test_get_documentation(args.docs_dir, args.source, args.document, args.heading))
    elif args.command == "download":
        asyncio.run(test_download_documentation(args.docs_dir, args.source, args.url))
    elif args.command == "list":
        asyncio.run(test_list_documentation(args.docs_dir, args.source))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()