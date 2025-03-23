#!/usr/bin/env python3
"""Test script for MCP FastMCP server."""
import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from almanac.mcp.fastmcp_server import TheAlmanacMCP

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def test_search_documentation(docs_dir: str, query: str, source_name: str = None):
    """Test search documentation tool."""
    logger.info(f"Testing search_documentation with query: {query}")
    
    # Get the tool function directly from TheAlmanacMCP
    server = TheAlmanacMCP(docs_dir=docs_dir)
    
    # Find the search_documentation tool in the FastMCP instance
    search_tool = None
    for tool_name, tool_func in server.mcp.tools.items():
        if tool_name == "search_documentation":
            search_tool = tool_func
            break
    
    if not search_tool:
        logger.error("search_documentation tool not found!")
        return
    
    # Call the tool function
    result = await search_tool(query=query, source_name=source_name)
    print(result)


async def test_list_documentation(docs_dir: str, source_name: str = None):
    """Test list documentation tool."""
    logger.info(f"Testing list_documentation")
    
    # Get the tool function directly from TheAlmanacMCP
    server = TheAlmanacMCP(docs_dir=docs_dir)
    
    # Find the list_documentation tool in the FastMCP instance
    list_tool = None
    for tool_name, tool_func in server.mcp.tools.items():
        if tool_name == "list_documentation":
            list_tool = tool_func
            break
    
    if not list_tool:
        logger.error("list_documentation tool not found!")
        return
    
    # Call the tool function
    result = await list_tool(source_name=source_name)
    print(result)


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Test MCP FastMCP server")
    parser.add_argument("--docs-dir", default="docs", help="Documentation directory")
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Search documentation
    search_parser = subparsers.add_parser("search", help="Test search_documentation tool")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--source", help="Source name")
    
    # List documentation
    list_parser = subparsers.add_parser("list", help="Test list_documentation tool")
    list_parser.add_argument("--source", help="Source name")
    
    args = parser.parse_args()
    
    if args.command == "search":
        asyncio.run(test_search_documentation(args.docs_dir, args.query, args.source))
    elif args.command == "list":
        asyncio.run(test_list_documentation(args.docs_dir, args.source))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()