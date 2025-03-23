"""Main entry point for the almanac package."""
from almanac.mcp.fastmcp_server import mcp

if __name__ == "__main__":
    # Configure logging
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    
    # Run the server
    mcp.run()
