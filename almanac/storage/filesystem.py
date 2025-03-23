"""Filesystem storage for documentation."""
import logging
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


class DocumentationStorage:
    """Filesystem-based documentation storage."""

    def __init__(self, docs_dir: str = "docs"):
        """
        Initialize the documentation storage.
        
        Args:
            docs_dir (str): Base directory for documentation storage
        """
        self.docs_dir = Path(docs_dir)
        self.docs_dir.mkdir(parents=True, exist_ok=True)
    
    def get_source_path(self, source_name: str) -> Path:
        """
        Get the path for a documentation source.
        
        Args:
            source_name (str): Name of the documentation source
            
        Returns:
            Path: Path to the documentation directory
        """
        return self.docs_dir / source_name
    
    def source_exists(self, source_name: str) -> bool:
        """
        Check if a documentation source exists.
        
        Args:
            source_name (str): Name of the documentation source
            
        Returns:
            bool: True if the source exists, False otherwise
        """
        return self.get_source_path(source_name).exists()
    
    def list_sources(self) -> List[str]:
        """
        List all documentation sources.
        
        Returns:
            List[str]: List of source names
        """
        return [p.name for p in self.docs_dir.iterdir() 
                if p.is_dir() and not p.name.startswith(".")]
    
    def list_documents(self, source_name: str) -> List[Path]:
        """
        List all documents for a source.
        
        Args:
            source_name (str): Name of the documentation source
            
        Returns:
            List[Path]: List of document paths
        """
        source_path = self.get_source_path(source_name)
        if not source_path.exists():
            return []
        
        return list(source_path.glob("*.md"))
    
    def get_document(self, source_name: str, document_name: str) -> Optional[str]:
        """
        Get the content of a document.
        
        Args:
            source_name (str): Name of the documentation source
            document_name (str): Name of the document
            
        Returns:
            Optional[str]: Document content, or None if not found
        """
        doc_path = self.get_source_path(source_name) / document_name
        if not doc_path.exists() or not doc_path.is_file():
            return None
        
        try:
            with open(doc_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading document {doc_path}: {str(e)}")
            return None
    
    def search_documents(
        self, source_name: str, query: str, context_lines: int = 2
    ) -> List[Dict[str, str]]:
        """
        Search for a query in a documentation source.
        
        Args:
            source_name (str): Name of the documentation source
            query (str): Search query
            context_lines (int): Number of context lines to include
            
        Returns:
            List[Dict[str, str]]: List of search results with document name,
                                 matching text, and context
        """
        results = []
        documents = self.list_documents(source_name)
        
        for doc_path in documents:
            try:
                with open(doc_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                matches = self._find_matches(content, query, context_lines)
                
                for match in matches:
                    results.append({
                        "document": doc_path.name,
                        "heading": self._find_heading(content, match["start_pos"]),
                        "text": match["text"],
                        "context": match["context"]
                    })
            except Exception as e:
                logger.error(f"Error searching document {doc_path}: {str(e)}")
        
        return results
    
    def search_all_documents(
        self, query: str, context_lines: int = 2
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Search for a query across all documentation sources.
        
        Args:
            query (str): Search query
            context_lines (int): Number of context lines to include
            
        Returns:
            Dict[str, List[Dict[str, str]]]: Dictionary of source names and search results
        """
        results = {}
        sources = self.list_sources()
        
        for source in sources:
            source_results = self.search_documents(source, query, context_lines)
            if source_results:
                results[source] = source_results
        
        return results
    
    def _find_matches(
        self, content: str, query: str, context_lines: int
    ) -> List[Dict[str, str]]:
        """
        Find all matches for a query in content.
        
        Args:
            content (str): Content to search
            query (str): Search query
            context_lines (int): Number of context lines to include
            
        Returns:
            List[Dict[str, str]]: List of matches with text and context
        """
        matches = []
        lines = content.split("\n")
        
        for i, line in enumerate(lines):
            if query.lower() in line.lower():
                # Get the match
                start_line = max(0, i - context_lines)
                end_line = min(len(lines), i + context_lines + 1)
                
                # Get context
                context = "\n".join(lines[start_line:end_line])
                
                # Find position in original content for heading extraction
                start_pos = 0
                for j in range(i):
                    start_pos += len(lines[j]) + 1  # +1 for newline
                
                matches.append({
                    "text": line,
                    "context": context,
                    "start_pos": start_pos
                })
        
        return matches
    
    def _find_heading(self, content: str, pos: int) -> str:
        """
        Find the heading for a position in content.
        
        Args:
            content (str): Content to search
            pos (int): Position in content
            
        Returns:
            str: Heading text, or empty string if not found
        """
        # Search backwards for a heading (# Heading)
        content_before = content[:pos]
        headings = re.findall(r'^(#+)\s+(.+?)$', content_before, re.MULTILINE)
        
        if headings:
            # Get the last heading
            return headings[-1][1]
        
        return ""