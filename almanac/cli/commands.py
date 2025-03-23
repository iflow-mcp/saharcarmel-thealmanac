"""Command line interface for TheAlmanac."""
import asyncio
import logging
from pathlib import Path
from typing import Optional

import click

from almanac.crawler.adapter import DocumentationCrawler
from almanac.storage.filesystem import DocumentationStorage
from almanac.mcp.server import MCPServer
from almanac.mcp.fastmcp_server import mcp

logger = logging.getLogger(__name__)


@click.group()
@click.option(
    "--docs-dir",
    default="docs",
    help="Directory to store documentation",
    type=click.Path(),
)
@click.option("--debug/--no-debug", default=False, help="Enable debug logging")
@click.pass_context
def cli(ctx, docs_dir: str, debug: bool):
    """TheAlmanac documentation assistant."""
    # Set up logging
    log_level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler()],
    )
    
    # Create documentation directory
    docs_path = Path(docs_dir)
    docs_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize crawler and storage
    ctx.ensure_object(dict)
    ctx.obj["docs_dir"] = docs_dir
    ctx.obj["crawler"] = DocumentationCrawler(docs_dir=docs_dir)
    ctx.obj["storage"] = DocumentationStorage(docs_dir=docs_dir)


@cli.command()
@click.argument("name")
@click.argument("url")
@click.pass_context
def add(ctx, name: str, url: str):
    """
    Add a documentation source.
    
    NAME is the name of the documentation source
    URL is the URL of the documentation website
    """
    crawler = ctx.obj["crawler"]
    crawler.add_source(name, url)
    click.echo(f"Added documentation source: {name} ({url})")


@cli.command()
@click.pass_context
def list(ctx):
    """List all documentation sources."""
    crawler = ctx.obj["crawler"]
    sources = crawler.get_sources()
    
    if not sources:
        click.echo("No documentation sources found.")
        return
    
    click.echo("Documentation sources:")
    for name, source in sources.items():
        click.echo(f"  {name}: {source['url']}")


@cli.command()
@click.argument("name")
@click.pass_context
def remove(ctx, name: str):
    """
    Remove a documentation source.
    
    NAME is the name of the documentation source
    """
    crawler = ctx.obj["crawler"]
    source = crawler.get_source(name)
    
    if not source:
        click.echo(f"Documentation source not found: {name}")
        return
    
    crawler.remove_source(name)
    click.echo(f"Removed documentation source: {name}")


@cli.command()
@click.argument("name", required=False)
@click.pass_context
def download(ctx, name: Optional[str] = None):
    """
    Download documentation.
    
    NAME is the name of the documentation source (optional)
    If NAME is not provided, all documentation sources will be downloaded.
    """
    crawler = ctx.obj["crawler"]
    
    if name:
        # Download specific source
        source = crawler.get_source(name)
        if not source:
            click.echo(f"Documentation source not found: {name}")
            return
        
        click.echo(f"Downloading documentation for {name}...")
        result = asyncio.run(crawler.download_documentation(name))
        
        if result:
            click.echo(f"Documentation for {name} downloaded successfully.")
        else:
            click.echo(f"Failed to download documentation for {name}.")
    else:
        # Download all sources
        sources = crawler.get_sources()
        if not sources:
            click.echo("No documentation sources found.")
            return
        
        click.echo(f"Downloading documentation for {len(sources)} sources...")
        results = asyncio.run(crawler.download_all_documentation())
        
        success_count = sum(1 for result in results.values() if result)
        click.echo(f"Downloaded documentation for {success_count}/{len(sources)} sources.")


@cli.command()
@click.argument("query")
@click.option(
    "--source",
    "-s",
    help="Name of the documentation source (defaults to all)",
)
@click.option(
    "--context-lines",
    "-c",
    default=2,
    help="Number of context lines to include",
    type=int,
)
@click.pass_context
def search(ctx, query: str, source: Optional[str] = None, context_lines: int = 2):
    """
    Search documentation.
    
    QUERY is the search query
    """
    storage = ctx.obj["storage"]
    
    if source:
        # Search specific source
        if not storage.source_exists(source):
            click.echo(f"Documentation source not found: {source}")
            return
        
        results = storage.search_documents(source, query, context_lines)
        if not results:
            click.echo(f"No results found for '{query}' in {source}.")
            return
        
        click.echo(f"Search results for '{query}' in {source}:")
        _display_results(results)
    else:
        # Search all sources
        all_results = storage.search_all_documents(query, context_lines)
        if not all_results:
            click.echo(f"No results found for '{query}'.")
            return
        
        click.echo(f"Search results for '{query}':")
        for source_name, results in all_results.items():
            click.echo(f"\nIn {source_name}:")
            _display_results(results)


def _display_results(results):
    """Display search results."""
    for i, result in enumerate(results, 1):
        doc = result["document"]
        heading = result["heading"]
        context = result["context"]
        
        click.echo(f"\n{i}. {doc}" + (f" ({heading})" if heading else ""))
        click.echo("---")
        click.echo(context)


@cli.command()
@click.option("--host", default="localhost", help="Server host")
@click.option("--port", default=8000, type=int, help="Server port")
@click.option(
    "--transport", 
    type=click.Choice(["stdio", "http"]), 
    default="http",
    help="Transport type (stdio for MCP, http for REST API)"
)
@click.pass_context
def serve(ctx, host: str, port: int, transport: str):
    """
    Start the MCP server.
    
    The server provides MCP tool access for LLMs.
    """
    docs_dir = ctx.obj["docs_dir"]
    
    if transport == "stdio":
        click.echo("Starting MCP server with stdio transport")
        click.echo("This mode is intended for integration with MCP clients")
        try:
            mcp.run(transport="stdio")
        except KeyboardInterrupt:
            click.echo("\nStopping server...")
    else:
        click.echo(f"Starting HTTP server at http://{host}:{port}")
        click.echo("Press Ctrl+C to stop the server")
        
        server = MCPServer(host=host, port=port, docs_dir=docs_dir)
        try:
            server.start()
        except KeyboardInterrupt:
            click.echo("\nStopping server...")
            server.stop()


if __name__ == "__main__":
    cli()
