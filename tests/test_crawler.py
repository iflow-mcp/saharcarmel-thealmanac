"""Tests for the crawler adapter."""
import asyncio
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from almanac.crawler.adapter import DocumentationCrawler


@pytest.fixture
def temp_docs_dir():
    """Create a temporary docs directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def test_crawler_init(temp_docs_dir):
    """Test crawler initialization."""
    crawler = DocumentationCrawler(docs_dir=temp_docs_dir)
    assert crawler.docs_dir == temp_docs_dir
    assert os.path.exists(crawler.sources_file)


def test_add_remove_source(temp_docs_dir):
    """Test adding and removing a documentation source."""
    crawler = DocumentationCrawler(docs_dir=temp_docs_dir)
    
    # Test adding a source
    crawler.add_source("test", "https://example.com")
    sources = crawler.get_sources()
    assert "test" in sources
    assert sources["test"]["url"] == "https://example.com"
    
    # Test getting a specific source
    source = crawler.get_source("test")
    assert source is not None
    assert source["url"] == "https://example.com"
    
    # Test removing a source
    crawler.remove_source("test")
    sources = crawler.get_sources()
    assert "test" not in sources