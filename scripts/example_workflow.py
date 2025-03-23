#!/usr/bin/env python3
"""Example workflow for TheAlmanac."""
import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from almanac.crawler.adapter import DocumentationCrawler
from almanac.search.text_search import DocumentationSearch
from almanac.storage.filesystem import DocumentationStorage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def example_workflow(docs_dir: str = "docs"):
    """Run an example workflow."""
    logger.info("Starting example workflow...")
    
    # Initialize components
    crawler = DocumentationCrawler(docs_dir=docs_dir)
    storage = DocumentationStorage(docs_dir=docs_dir)
    search = DocumentationSearch(storage=storage)
    
    # Step 1: Add a documentation source
    source_name = "uv"
    source_url = "https://docs.astral.sh/uv/"
    
    logger.info(f"Adding documentation source: {source_name} ({source_url})")
    crawler.add_source(source_name, source_url)
    
    # Step 2: Download documentation
    logger.info(f"Downloading documentation for {source_name}...")
    output_dir = await crawler.download_documentation(source_name)
    
    if not output_dir:
        logger.error(f"Failed to download documentation for {source_name}")
        return
    
    logger.info(f"Documentation downloaded to {output_dir}")
    
    # Step 3: List available documents
    documents = storage.list_documents(source_name)
    logger.info(f"Available documents for {source_name}:")
    for doc in documents:
        logger.info(f"  - {doc.name}")
    
    # Step 4: Search for something
    query = "install"
    logger.info(f"Searching for '{query}' in {source_name}...")
    results = search.basic_search(query, source_name)
    
    if not results or not results.get(source_name):
        logger.info(f"No results found for '{query}' in {source_name}")
    else:
        source_results = results[source_name]
        logger.info(f"Found {len(source_results)} results for '{query}' in {source_name}")
        
        for i, result in enumerate(source_results[:3], 1):  # Show top 3 results
            doc = result["document"]
            heading = result["heading"]
            context = result["context"]
            
            logger.info(f"\nResult {i}: {doc}" + (f" ({heading})" if heading else ""))
            logger.info("---")
            logger.info(context)
    
    logger.info("\nExample workflow completed!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run example workflow")
    parser.add_argument("--docs-dir", default="docs", help="Documentation directory")
    
    args = parser.parse_args()
    
    asyncio.run(example_workflow(args.docs_dir))