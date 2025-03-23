#!/usr/bin/env python3
"""Test script for MCP server."""
import argparse
import json
import logging
import sys
import urllib.request
import urllib.error
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def get_tools(host: str = "localhost", port: int = 8000):
    """Get tools from the MCP server."""
    url = f"http://{host}:{port}/tools"
    
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data
    except urllib.error.URLError as e:
        logger.error(f"Error getting tools: {str(e)}")
        return None


def execute_tool(
    tool_name: str, params: dict, host: str = "localhost", port: int = 8000
):
    """Execute a tool on the MCP server."""
    url = f"http://{host}:{port}/execute"
    
    request_data = {
        "tool": tool_name,
        "params": params
    }
    
    request_body = json.dumps(request_data).encode("utf-8")
    
    req = urllib.request.Request(
        url,
        data=request_body,
        headers={"Content-Type": "application/json"}
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data
    except urllib.error.URLError as e:
        logger.error(f"Error executing tool: {str(e)}")
        return None


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Test MCP server")
    parser.add_argument("--host", default="localhost", help="Server host")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Get tools
    tools_parser = subparsers.add_parser("tools", help="Get available tools")
    
    # Execute tool
    execute_parser = subparsers.add_parser("execute", help="Execute a tool")
    execute_parser.add_argument("tool", help="Tool name")
    execute_parser.add_argument("params", help="Tool parameters (JSON string)")
    
    args = parser.parse_args()
    
    if args.command == "tools":
        tools = get_tools(args.host, args.port)
        if tools:
            print(json.dumps(tools, indent=2))
    elif args.command == "execute":
        params = json.loads(args.params)
        result = execute_tool(args.tool, params, args.host, args.port)
        if result:
            print(json.dumps(result, indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()