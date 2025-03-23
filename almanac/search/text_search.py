"""Text search functionality for documentation."""
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from almanac.storage.filesystem import DocumentationStorage

logger = logging.getLogger(__name__)


class DocumentationSearch:
    """Search functionality for documentation."""
    
    def __init__(self, storage: DocumentationStorage):
        """
        Initialize the search engine.
        
        Args:
            storage (DocumentationStorage): Documentation storage system
        """
        self.storage = storage
    
    def basic_search(
        self, 
        query: str, 
        source_name: Optional[str] = None,
        context_lines: int = 2,
        max_results: Optional[int] = None
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Perform a basic keyword search across documentation.
        
        Args:
            query (str): Search query
            source_name (Optional[str]): Specific source to search, or None for all
            context_lines (int): Number of context lines to include
            max_results (Optional[int]): Maximum number of results to return
            
        Returns:
            Dict[str, List[Dict[str, str]]]: Dictionary of source names and search results
        """
        if source_name:
            results = {}
            source_results = self.storage.search_documents(
                source_name, query, context_lines
            )
            if source_results:
                if max_results:
                    source_results = source_results[:max_results]
                results[source_name] = source_results
            return results
        else:
            results = self.storage.search_all_documents(query, context_lines)
            if max_results:
                # Limit results across all sources
                total_count = 0
                for source, source_results in list(results.items()):
                    if total_count >= max_results:
                        results[source] = []
                    else:
                        available_slots = max_results - total_count
                        results[source] = source_results[:available_slots]
                        total_count += len(results[source])
            return results
    
    def search_by_heading(
        self,
        heading_query: str,
        source_name: Optional[str] = None,
        max_results: Optional[int] = None
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Search for sections by heading.
        
        Args:
            heading_query (str): Heading query
            source_name (Optional[str]): Specific source to search, or None for all
            max_results (Optional[int]): Maximum number of results to return
            
        Returns:
            Dict[str, List[Dict[str, str]]]: Dictionary of source names and search results
        """
        results = {}
        sources = [source_name] if source_name else self.storage.list_sources()
        
        for source in sources:
            if not self.storage.source_exists(source):
                continue
                
            source_results = []
            documents = self.storage.list_documents(source)
            
            for doc_path in documents:
                content = self.storage.get_document(source, doc_path.name)
                if not content:
                    continue
                
                # Find all headings and their content
                heading_matches = re.finditer(
                    r'^(#+)\s+(.+?)$', content, re.MULTILINE
                )
                
                for match in heading_matches:
                    heading_level = len(match.group(1))
                    heading_text = match.group(2)
                    
                    if heading_query.lower() in heading_text.lower():
                        # Find the content under this heading
                        start_pos = match.end()
                        next_heading = re.search(
                            r'^#{1,%d}\s+' % heading_level, 
                            content[start_pos:],
                            re.MULTILINE
                        )
                        
                        if next_heading:
                            end_pos = start_pos + next_heading.start()
                            section_content = content[start_pos:end_pos].strip()
                        else:
                            section_content = content[start_pos:].strip()
                        
                        source_results.append({
                            "document": doc_path.name,
                            "heading": heading_text,
                            "text": section_content[:100] + "..." if len(section_content) > 100 else section_content,
                            "context": section_content
                        })
            
            if source_results:
                if max_results:
                    source_results = source_results[:max_results]
                results[source] = source_results
        
        return results
    
    def get_section_by_heading(
        self,
        source_name: str,
        document_name: str,
        heading_text: str
    ) -> Optional[str]:
        """
        Get a specific section by heading.
        
        Args:
            source_name (str): Name of the documentation source
            document_name (str): Name of the document
            heading_text (str): Exact heading text to find
            
        Returns:
            Optional[str]: Section content, or None if not found
        """
        content = self.storage.get_document(source_name, document_name)
        if not content:
            return None
        
        # Find the specific heading
        heading_pattern = re.escape(heading_text)
        heading_match = re.search(
            r'^(#+)\s+' + heading_pattern + r'$',
            content,
            re.MULTILINE
        )
        
        if not heading_match:
            return None
        
        heading_level = len(heading_match.group(1))
        start_pos = heading_match.end()
        
        # Find the next heading of same or higher level
        next_heading = re.search(
            r'^#{1,%d}\s+' % heading_level,
            content[start_pos:],
            re.MULTILINE
        )
        
        if next_heading:
            end_pos = start_pos + next_heading.start()
            return content[start_pos:end_pos].strip()
        else:
            return content[start_pos:].strip()
    
    def format_results_for_display(
        self, results: Dict[str, List[Dict[str, str]]]
    ) -> str:
        """
        Format search results for display.
        
        Args:
            results (Dict[str, List[Dict[str, str]]]): Search results
            
        Returns:
            str: Formatted results
        """
        if not results:
            return "No results found."
        
        output = []
        for source, source_results in results.items():
            if not source_results:
                continue
                
            output.append(f"\nResults from {source}:")
            
            for i, result in enumerate(source_results, 1):
                doc = result["document"]
                heading = result["heading"]
                context = result["context"]
                
                output.append(f"\n{i}. {doc}" + (f" ({heading})" if heading else ""))
                output.append("---")
                output.append(context)
        
        return "\n".join(output)