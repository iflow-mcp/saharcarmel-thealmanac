"""TheAlmanac MCP server for documentation assistance."""
import logging
import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

from almanac.crawler.adapter import DocumentationCrawler
from almanac.search.text_search import DocumentationSearch
from almanac.storage.filesystem import DocumentationStorage

# Create the MCP server
mcp = FastMCP(
    "the-almanac",
    dependencies=["click", "pyyaml", "crawl4ai>=0.4.243", "mcp[cli]>=1.5.0"]
)

# Initialize components based on environment or defaults
docs_dir = os.getenv("ALMANAC_DOCS_DIR", "docs")
storage = DocumentationStorage(docs_dir=docs_dir)
search = DocumentationSearch(storage=storage)
crawler = DocumentationCrawler(docs_dir=docs_dir)


@mcp.resource("docs://{source_name}/{document_name}")
def get_document(source_name: str, document_name: str) -> str:
    """Get a specific document's content.
    
    Args:
        source_name: Name of the documentation source
        document_name: Name of the document
        
    Returns:
        The document content
    """
    content = storage.get_document(source_name, document_name)
    if not content:
        return f"Document {source_name}/{document_name} not found."
    return content


@mcp.resource("docs://{source_name}")
def list_documents(source_name: str) -> str:
    """List documents in a source.
    
    Args:
        source_name: Name of the documentation source
        
    Returns:
        List of documents in the source
    """
    if not storage.source_exists(source_name):
        return f"Documentation source '{source_name}' not found."
    
    documents = storage.list_documents(source_name)
    if not documents:
        return f"No documents found for {source_name}."
    
    doc_list = [f"- {doc.name}" for doc in documents]
    return "\n".join(doc_list)


@mcp.resource("docs://sources")
def list_sources() -> str:
    """List all documentation sources.
    
    Returns:
        List of available documentation sources
    """
    sources = crawler.get_sources()
    available_sources = storage.list_sources()
    
    if not sources and not available_sources:
        return "No documentation sources found."
    
    result = []
    for name, source in sources.items():
        downloaded = name in available_sources
        status = "✅ Downloaded" if downloaded else "❌ Not downloaded"
        result.append(f"- **{name}**: {source.get('url')} ({status})")
    
    return "\n".join(result)


@mcp.tool()
async def search_documentation(
    query: str, 
    source_name: Optional[str] = None, 
    max_results: int = 5
) -> str:
    """Search documentation for relevant information.
    
    Args:
        query: The search query
        source_name: Optional name of the documentation source to search
            (omit to search all)
        max_results: Maximum number of results to return (default: 5)
        
    Returns:
        Relevant documentation that matches the search query
    """
    results = search.basic_search(
        query, source_name, context_lines=3, max_results=max_results
    )
    
    if not results:
        return f"No results found for '{query}'."
    
    formatted_results = []
    for source, source_results in results.items():
        formatted_results.append(f"\n## Results from {source}:\n")
        
        for i, result in enumerate(source_results, 1):
            doc = result["document"]
            heading = result["heading"]
            context = result["context"]
            
            title = f"### {i}. {doc}"
            if heading:
                title += f" ({heading})"
            formatted_results.append(title)
            formatted_results.append(f"```\n{context}\n```\n")
    
    return "\n".join(formatted_results)


@mcp.tool()
async def download_documentation(source_name: str, url: str) -> str:
    """Download documentation from a URL.
    
    Args:
        source_name: Name to identify the documentation source
        url: URL of the documentation website
        
    Returns:
        Status message indicating success or failure
    """
    # Check if source already exists
    existing_source = crawler.get_source(source_name)
    if existing_source:
        # Update the URL if needed
        if existing_source.get("url") != url:
            crawler.remove_source(source_name)
            crawler.add_source(source_name, url)
    else:
        # Add new source
        crawler.add_source(source_name, url)
    
    # Download documentation
    try:
        output_dir = await crawler.download_documentation(source_name)
        if not output_dir:
            return f"Failed to download documentation for {source_name}."
        
        success_msg = (
            f"Successfully downloaded documentation for {source_name} "
            f"from {url}. Stored in {output_dir}."
        )
        return success_msg
    except Exception as e:
        logging.error(f"Error downloading documentation: {str(e)}")
        return f"Error downloading documentation: {str(e)}"


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    
    # Run the server
    mcp.run()
