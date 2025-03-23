"""MCP server for documentation retrieval."""
import asyncio
import json
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict, Any, List, Optional, Tuple, Union

from almanac.mcp.tools import get_tools_definition, execute_tool

logger = logging.getLogger(__name__)


class MCPRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for MCP server."""
    
    def __init__(self, *args, docs_dir: str = "docs", **kwargs):
        """
        Initialize the request handler.
        
        Args:
            docs_dir (str): Documentation directory
        """
        self.docs_dir = docs_dir
        super().__init__(*args, **kwargs)
    
    def _send_response(self, status_code: int, data: Dict[str, Any]) -> None:
        """
        Send a JSON response.
        
        Args:
            status_code (int): HTTP status code
            data (Dict[str, Any]): Response data
        """
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        
        response = json.dumps(data).encode("utf-8")
        self.wfile.write(response)
    
    def do_GET(self) -> None:
        """Handle GET requests."""
        if self.path == "/tools":
            # Return tools definition
            tools_def = get_tools_definition(self.docs_dir)
            self._send_response(200, tools_def)
        else:
            self._send_response(404, {"error": "Not found"})
    
    def do_POST(self) -> None:
        """Handle POST requests."""
        if self.path == "/execute":
            # Execute a tool
            content_length = int(self.headers.get("Content-Length", 0))
            request_body = self.rfile.read(content_length).decode("utf-8")
            
            try:
                request_data = json.loads(request_body)
                tool_name = request_data.get("tool")
                params = request_data.get("params", {})
                
                if not tool_name:
                    self._send_response(400, {"error": "Tool name is required"})
                    return
                
                # Execute the tool
                try:
                    result = asyncio.run(execute_tool(tool_name, params, self.docs_dir))
                    self._send_response(200, {"result": result})
                except Exception as e:
                    logger.error(f"Error executing tool {tool_name}: {str(e)}")
                    self._send_response(500, {"error": f"Error executing tool: {str(e)}"})
            
            except json.JSONDecodeError:
                self._send_response(400, {"error": "Invalid JSON"})
            
        else:
            self._send_response(404, {"error": "Not found"})


class MCPServer:
    """MCP server for documentation retrieval."""
    
    def __init__(self, host: str = "localhost", port: int = 8000, docs_dir: str = "docs"):
        """
        Initialize the MCP server.
        
        Args:
            host (str): Server host
            port (int): Server port
            docs_dir (str): Documentation directory
        """
        self.host = host
        self.port = port
        self.docs_dir = docs_dir
        self.server = None
    
    def start(self) -> None:
        """Start the MCP server."""
        # Create a request handler class that includes docs_dir
        docs_dir = self.docs_dir
        
        class RequestHandler(MCPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, docs_dir=docs_dir, **kwargs)
        
        # Create and start the server
        self.server = HTTPServer((self.host, self.port), RequestHandler)
        
        logger.info(f"MCP server started at http://{self.host}:{self.port}")
        logger.info("Press Ctrl+C to stop the server")
        
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            logger.info("Stopping MCP server...")
            self.server.server_close()
    
    def stop(self) -> None:
        """Stop the MCP server."""
        if self.server:
            self.server.server_close()
            logger.info("MCP server stopped")


def main():
    """Run the MCP server."""
    import argparse
    
    parser = argparse.ArgumentParser(description="MCP server for documentation retrieval")
    parser.add_argument("--host", default="localhost", help="Server host")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    parser.add_argument("--docs-dir", default="docs", help="Documentation directory")
    
    args = parser.parse_args()
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    
    # Start the server
    server = MCPServer(host=args.host, port=args.port, docs_dir=args.docs_dir)
    server.start()


if __name__ == "__main__":
    main()