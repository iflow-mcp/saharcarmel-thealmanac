"""Adapter for markdownCLICrawler."""
import asyncio
import logging
import os
from pathlib import Path
from typing import Dict, Optional, List

import yaml
from urllib.parse import urlparse

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai.content_filter_strategy import PruningContentFilter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


def get_safe_filename(url: str) -> str:
    """Convert URL to a safe filename."""
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        return "index.md"

    # Replace unsafe characters
    safe_name = path.replace("/", "_").replace("\\", "_")
    return f"{safe_name}.md"


def get_url_from_link(link) -> str:
    """Extract URL from a link object."""
    if isinstance(link, str):
        return link
    elif isinstance(link, dict):
        return link.get("href", "")
    return ""


def should_process_url(url: str, base_domain: str) -> bool:
    """Determine if a URL should be processed based on filtering rules."""
    parsed = urlparse(url)

    # Skip if not from same domain
    if parsed.netloc != base_domain:
        return False

    # Skip fragment URLs
    if "#" in url:
        return False

    return True


async def crawl_documentation(
    url: str, 
    source_name: str, 
    docs_dir: str = "docs", 
    timeout: int = 1800
) -> Path:
    """
    Crawl a documentation website and save all pages as markdown files.
    
    Args:
        url (str): The URL of the documentation website
        source_name (str): Name of the documentation source (e.g., "python")
        docs_dir (str): Base directory to store documentation
        timeout (int): Maximum time in seconds for crawling
        
    Returns:
        Path: The path where documentation was saved
    """
    # Create full output path
    output_dir = Path(docs_dir) / source_name
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Starting crawl for {source_name} from {url}")
    logger.info(f"Output will be saved to {output_dir}")
    
    # Configure browser
    browser_cfg = BrowserConfig(headless=True)
    
    # Configure crawler for link extraction
    link_extraction_cfg = CrawlerRunConfig(
        word_count_threshold=0,
        excluded_tags=[],
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter(threshold=0.1),
            options={"ignore_links": False}
        ),
        cache_mode="BYPASS"
    )
    
    # Configure crawler for content extraction
    content_extraction_cfg = CrawlerRunConfig(
        word_count_threshold=15,
        excluded_tags=[
            # Common navigation and non-content elements
            "script", "style", "nav", "header", "footer", "aside",
            ".sidebar", "#sidebar", ".menu", "#menu", ".navigation", "#navigation",
            "[role='navigation']", ".nav-menu", ".nav-list", ".table-of-contents",
            ".toc", "#toc", "*[class*='sidebar']", "*[class*='navigation']",
            "*[class*='nav-']", "*[id*='sidebar']", "*[id*='navigation']", 
            "*[id*='nav-']", "*[class*='menu']", "*[id*='menu']"
        ],
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter(threshold=0.3),
            options={
                "ignore_links": True,
                "ignore_navigation": True,
                "main_content_only": True,
                "remove_navigation_elements": True,
                "clean_documentation_artifacts": True,
                "strip_empty_headings": True,
                "remove_duplicate_content": True
            }
        ),
        cache_mode="BYPASS"
    )
    
    # Track processed URLs and processing time
    processed_urls = set()
    start_time = asyncio.get_event_loop().time()
    
    # Initialize crawler
    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        # Get base domain for filtering
        base_domain = urlparse(url).netloc
        
        # First get all links from the main page
        main_result = await crawler.arun(url, config=link_extraction_cfg)
        internal_links = main_result.links.get("internal", [])
        
        # Process the main page
        main_content = await crawler.arun(url, config=content_extraction_cfg)
        main_filename = get_safe_filename(url)
        main_path = output_dir / main_filename
        
        with open(main_path, "w", encoding="utf-8") as f:
            f.write(main_content.markdown)
        
        processed_urls.add(url)
        
        # Process each internal link
        for link in internal_links:
            # Check timeout
            if asyncio.get_event_loop().time() - start_time > timeout:
                logger.warning(f"Timeout reached after {timeout} seconds")
                break
            
            try:
                link_url = get_url_from_link(link)
                if not link_url or link_url in processed_urls:
                    continue
                
                if not should_process_url(link_url, base_domain):
                    continue
                
                # Add delay between requests
                await asyncio.sleep(0.5)
                
                # Get content
                result = await crawler.arun(link_url, config=content_extraction_cfg)
                
                if result and result.success:
                    filename = get_safe_filename(link_url)
                    output_path = output_dir / filename
                    
                    with open(output_path, "w", encoding="utf-8") as f:
                        f.write(result.markdown)
                    
                    processed_urls.add(link_url)
                
            except Exception as e:
                logger.error(f"Error processing {link}: {str(e)}")
                continue
    
    logger.info(f"Completed crawl for {source_name}. Processed {len(processed_urls)} pages.")
    return output_dir


class DocumentationCrawler:
    """Adapter for the markdownCLICrawler."""
    
    def __init__(self, docs_dir: str = "docs"):
        """
        Initialize the crawler adapter.
        
        Args:
            docs_dir (str): Base directory to store documentation
        """
        self.docs_dir = docs_dir
        Path(docs_dir).mkdir(parents=True, exist_ok=True)
        self.sources_file = Path(docs_dir) / "sources.yaml"
        self.sources = {}  # Initialize empty sources dict first
        self.sources = self._load_sources()
    
    def _load_sources(self) -> Dict[str, Dict[str, str]]:
        """Load sources from the sources file."""
        if not self.sources_file.exists():
            # Create empty sources file if it doesn't exist
            self._save_sources()
            return {}
        
        try:
            with open(self.sources_file, "r") as f:
                sources = yaml.safe_load(f) or {}
            return sources
        except Exception as e:
            logger.error(f"Error loading sources: {str(e)}")
            return {}
    
    def _save_sources(self) -> None:
        """Save sources to the sources file."""
        with open(self.sources_file, "w") as f:
            yaml.dump(self.sources, f)
    
    def add_source(self, name: str, url: str) -> None:
        """
        Add a documentation source.
        
        Args:
            name (str): Name of the documentation source
            url (str): URL of the documentation website
        """
        self.sources[name] = {"url": url}
        self._save_sources()
        logger.info(f"Added source: {name} ({url})")
    
    def remove_source(self, name: str) -> None:
        """
        Remove a documentation source.
        
        Args:
            name (str): Name of the documentation source
        """
        if name in self.sources:
            del self.sources[name]
            self._save_sources()
            logger.info(f"Removed source: {name}")
    
    def get_sources(self) -> Dict[str, Dict[str, str]]:
        """Get all documentation sources."""
        return self.sources
    
    def get_source(self, name: str) -> Optional[Dict[str, str]]:
        """Get a specific documentation source."""
        return self.sources.get(name)
    
    async def download_documentation(self, name: str) -> Optional[Path]:
        """
        Download documentation for a source.
        
        Args:
            name (str): Name of the documentation source
            
        Returns:
            Optional[Path]: The path where documentation was saved, or None if failed
        """
        source = self.get_source(name)
        if not source:
            logger.error(f"Source not found: {name}")
            return None
        
        url = source.get("url")
        if not url:
            logger.error(f"URL not found for source: {name}")
            return None
        
        try:
            output_dir = await crawl_documentation(url, name, self.docs_dir)
            return output_dir
        except Exception as e:
            logger.error(f"Error downloading documentation for {name}: {str(e)}")
            return None
    
    async def download_all_documentation(self) -> Dict[str, bool]:
        """
        Download documentation for all sources.
        
        Returns:
            Dict[str, bool]: Dictionary of source names and success status
        """
        results = {}
        for name in self.sources:
            result = await self.download_documentation(name)
            results[name] = result is not None
        return results
    
    def list_documentation_files(self, name: str) -> List[Path]:
        """
        List all documentation files for a source.
        
        Args:
            name (str): Name of the documentation source
            
        Returns:
            List[Path]: List of documentation file paths
        """
        docs_path = Path(self.docs_dir) / name
        if not docs_path.exists():
            return []
        
        return list(docs_path.glob("*.md"))