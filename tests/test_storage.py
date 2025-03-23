"""Tests for the filesystem storage."""
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from almanac.storage.filesystem import DocumentationStorage


@pytest.fixture
def temp_docs_dir():
    """Create a temporary docs directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def sample_docs(temp_docs_dir):
    """Create sample documentation for testing."""
    # Create source directory
    source_dir = Path(temp_docs_dir) / "python"
    source_dir.mkdir(parents=True, exist_ok=True)
    
    # Create sample documents
    doc1 = source_dir / "index.md"
    doc1.write_text("""# Python Documentation
    
This is a sample document for testing.

## Functions

Python has many built-in functions like `print()` and `len()`.

## Classes

Python supports object-oriented programming.
""")
    
    doc2 = source_dir / "tutorial.md"
    doc2.write_text("""# Python Tutorial
    
This is a tutorial for Python.

## Getting Started

First, install Python from python.org.

## Basic Syntax

Python uses indentation for blocks.
""")
    
    return temp_docs_dir


def test_storage_init(temp_docs_dir):
    """Test storage initialization."""
    storage = DocumentationStorage(docs_dir=temp_docs_dir)
    assert storage.docs_dir == Path(temp_docs_dir)
    assert os.path.exists(temp_docs_dir)


def test_list_sources(sample_docs):
    """Test listing sources."""
    storage = DocumentationStorage(docs_dir=sample_docs)
    sources = storage.list_sources()
    assert "python" in sources


def test_list_documents(sample_docs):
    """Test listing documents."""
    storage = DocumentationStorage(docs_dir=sample_docs)
    documents = storage.list_documents("python")
    assert len(documents) == 2
    
    doc_names = [doc.name for doc in documents]
    assert "index.md" in doc_names
    assert "tutorial.md" in doc_names


def test_get_document(sample_docs):
    """Test getting a document."""
    storage = DocumentationStorage(docs_dir=sample_docs)
    
    # Test existing document
    content = storage.get_document("python", "index.md")
    assert content is not None
    assert "# Python Documentation" in content
    
    # Test non-existent document
    content = storage.get_document("python", "nonexistent.md")
    assert content is None


def test_search_documents(sample_docs):
    """Test searching documents."""
    storage = DocumentationStorage(docs_dir=sample_docs)
    
    # Test search with results
    results = storage.search_documents("python", "functions")
    assert len(results) > 0  # We might get multiple matches
    assert any(result["document"] == "index.md" for result in results)
    assert any("Python has many built-in functions" in result["context"] for result in results)
    
    # Test search with no results
    results = storage.search_documents("python", "nonexistent")
    assert len(results) == 0