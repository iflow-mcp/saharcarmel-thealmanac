"""FastMCP server for TheAlmanac."""
import asyncio
import json
import logging
import signal
import threading
from pathlib import Path
from typing import Optional
from uuid import UUID

from mcp.server.fastmcp import FastMCP

from almanac.search.text_search import DocumentationSearch
from almanac.storage.filesystem import DocumentationStorage
from almanac.tasks.models import TaskStatus
from almanac.tasks.queue import TaskQueue
from almanac.tasks.store import TaskStore
from almanac.tasks.worker import TaskWorker

logger = logging.getLogger(__name__)

# Initialize core components
docs_dir = Path("docs")
storage = DocumentationStorage(docs_dir=str(docs_dir))
search = DocumentationSearch(storage=storage)

# Initialize task system
task_queue = TaskQueue()
task_store = TaskStore()
worker = TaskWorker(task_queue, task_store, docs_dir)

# Tool definitions
TOOL_DEFS = {
    "search_documentation": {
        "description": "Search documentation for relevant information",
        "parameters": {
            "query": {"type": "string", "description": "The search query"},
            "source_name": {
                "type": "string", 
                "description": "Optional source to search",
                "optional": True
            },
            "max_results": {
                "type": "integer",
                "description": "Max results to return",
                "default": 5
            }
        }
    },
    "get_documentation": {
        "description": "Get specific documentation content",
        "parameters": {
            "source_name": {
                "type": "string",
                "description": "Documentation source name"
            },
            "document_name": {
                "type": "string",
                "description": "Document name"
            },
            "heading": {
                "type": "string",
                "description": "Optional section heading",
                "optional": True
            }
        }
    },
    "download_documentation": {
        "description": "Start downloading documentation from a URL (async)",
        "parameters": {
            "source_name": {
                "type": "string",
                "description": "Source identifier"
            },
            "url": {
                "type": "string",
                "description": "Documentation URL"
            }
        }
    },
    "get_task_status": {
        "description": "Get the status of an asynchronous task",
        "parameters": {
            "task_id": {
                "type": "string",
                "description": "Task ID to check"
            }
        }
    },
    "list_documentation": {
        "description": "List available documentation sources or documents",
        "parameters": {
            "source_name": {
                "type": "string",
                "description": "Optional source to list",
                "optional": True
            }
        }
    }
}

# Create the MCP server
mcp = FastMCP(
    "the-almanac",
    json.dumps({"capabilities": {"tools": TOOL_DEFS}})
)


# Start worker in background thread
worker_thread = threading.Thread(
    target=lambda: asyncio.new_event_loop().run_until_complete(worker.start()),
    daemon=True
)
worker_thread.start()


def setup_signal_handlers():
    """Set up signal handlers for graceful shutdown."""
    def signal_handler(sig, frame):
        logger.info(f"Received signal {sig}, stopping worker...")
        try:
            # Get the current event loop if it exists
            loop = asyncio.get_event_loop()
        except RuntimeError:
            # Create a new event loop only if necessary
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(worker.stop())
        except Exception as e:
            logger.error(f"Error stopping worker: {e}")
        finally:
            if not loop.is_closed():
                loop.close()

    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, signal_handler)


# Set up signal handlers if this is the main thread
if threading.current_thread() is threading.main_thread():
    setup_signal_handlers()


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
async def get_documentation(
    source_name: str, 
    document_name: str, 
    heading: Optional[str] = None
) -> str:
    """Get specific documentation content.
    
    Args:
        source_name: Name of the documentation source
        document_name: Name of the document (e.g., 'index.md')
        heading: Optional heading to retrieve a specific section
        
    Returns:
        The requested documentation content
    """
    if heading:
        # Get specific section
        section = search.get_section_by_heading(
            source_name, document_name, heading
        )
        if not section:
            msg = (
                f"Section '{heading}' not found in "
                f"{source_name}/{document_name}"
            )
            return f"{msg}."
        content = section
    else:
        # Get full document
        content = storage.get_document(source_name, document_name)
        if not content:
            error_msg = (
                f"Document {source_name}/{document_name} not found."
            )
            return error_msg
    
    return f"# {document_name} ({source_name})\n\n{content}"


@mcp.tool()
async def download_documentation(source_name: str, url: str) -> str:
    """Start downloading documentation from a URL (async).
    
    Args:
        source_name: Name to identify the documentation source
        url: URL of the documentation website
        
    Returns:
        Task ID to track the download progress
    """
    # Create a background task
    task_id = await task_queue.create_task(
        task_type="download_documentation",
        params={"source_name": source_name, "url": url}
    )
    
    return (
        f"Download started with task ID: {task_id}\n"
        "Use get_task_status to check progress."
    )


@mcp.tool()
async def get_task_status(task_id: str) -> str:
    """Get the status of an asynchronous task.
    
    Args:
        task_id: The ID of the task to check
        
    Returns:
        Status information for the task
    """
    task = await task_queue.get_task(UUID(task_id))
    if not task:
        return f"Task {task_id} not found."
    
    message = f"Task: {task.type}\n"
    message += f"Status: {task.status.value}\n"
    message += f"Progress: {task.progress:.1f}%\n"
    message += f"Message: {task.message}\n"
    
    if task.status == TaskStatus.COMPLETED:
        result = await task_store.get_result(task.id)
        if result:
            message += "\nResult:\n"
            try:
                result_dict = eval(result.content)
                message += json.dumps(result_dict, indent=2)
            except Exception:
                message += result.content
    elif task.status == TaskStatus.FAILED:
        result = await task_store.get_result(task.id)
        if result and result.error:
            message += f"\nError: {result.error}"
    
    return message


@mcp.tool()
async def list_documentation(source_name: Optional[str] = None) -> str:
    """List available documentation sources or documents.
    
    Args:
        source_name: Optional name of the documentation source to list
            documents for
        
    Returns:
        List of available sources or documents
    """
    if source_name:
        # List documents for a specific source
        if not storage.source_exists(source_name):
            return f"Documentation source '{source_name}' not found."
        
        documents = storage.list_documents(source_name)
        if not documents:
            return f"No documents found for {source_name}."
        
        doc_list = [f"- {doc.name}" for doc in documents]
        return f"# Documents in {source_name}:\n\n" + "\n".join(doc_list)
    else:
        # List all sources
        available_sources = storage.list_sources()
        if not available_sources:
            return "No documentation sources found."
        
        result = ["# Available documentation sources:\n"]
        for source in available_sources:
            result.append(f"- **{source}**")
        
        return "\n".join(result)


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )
    
    # Run the server
    mcp.run()
