"""Web search tool for gathering information from the internet."""

import json
import logging
from typing import Any, Dict, List, Optional
import requests
from bs4 import BeautifulSoup

from .tool_base import ToolBase
from config.settings import get_settings

logger = logging.getLogger(__name__)


class WebSearchTool(ToolBase):
    """Tool for web search and content extraction."""
    
    def __init__(self):
        """Initialize the web search tool."""
        super().__init__(
            name="web_search",
            description="Search the web and extract content from web pages"
        )
        self.settings = get_settings()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def _run(self, action: str, **kwargs) -> Any:
        """Execute web search operations.
        
        Args:
            action: The search operation to perform
            **kwargs: Arguments specific to each action
            
        Returns:
            Result of the search operation
        """
        action_map = {
            "search": self._search_web,
            "scrape": self._scrape_url,
            "extract_text": self._extract_text,
            "get_links": self._get_links
        }
        
        if action not in action_map:
            raise ValueError(f"Unknown action: {action}. Available actions: {list(action_map.keys())}")
        
        return action_map[action](**kwargs)
    
    def _search_web(self, query: str, num_results: int = 10, 
                   search_engine: str = "serper") -> List[Dict[str, Any]]:
        """Search the web for information.
        
        Args:
            query: Search query
            num_results: Number of results to return
            search_engine: Search engine to use ('serper' or 'duckduckgo')
            
        Returns:
            List of search results
        """
        if search_engine == "serper":
            return self._search_serper(query, num_results)
        elif search_engine == "duckduckgo":
            return self._search_duckduckgo(query, num_results)
        else:
            raise ValueError(f"Unsupported search engine: {search_engine}")
    
    def _search_serper(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """Search using Serper API.
        
        Args:
            query: Search query
            num_results: Number of results
            
        Returns:
            List of search results
        """
        if not self.settings.serper_api_key:
            raise ValueError("Serper API key not configured")
        
        url = "https://google.serper.dev/search"
        headers = {
            "X-API-KEY": self.settings.serper_api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "q": query,
            "num": num_results
        }
        
        try:
            response = self.session.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            # Process organic results
            for item in data.get("organic", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "snippet": item.get("snippet", ""),
                    "source": "serper"
                })
            
            logger.info(f"Found {len(results)} search results for: {query}")
            return results
            
        except requests.RequestException as e:
            logger.error(f"Serper search failed: {e}")
            raise Exception(f"Search failed: {e}")
    
    def _search_duckduckgo(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo (simplified).
        
        Args:
            query: Search query
            num_results: Number of results
            
        Returns:
            List of search results
        """
        try:
            # This is a simplified implementation
            # For production, consider using the duckduckgo-search library
            url = "https://duckduckgo.com/html/"
            params = {"q": query}
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            # Parse DuckDuckGo results (this is simplified)
            for result in soup.find_all('div', class_='result')[:num_results]:
                title_elem = result.find('a', class_='result__a')
                snippet_elem = result.find('a', class_='result__snippet')
                
                if title_elem:
                    results.append({
                        "title": title_elem.get_text(strip=True),
                        "url": title_elem.get('href', ''),
                        "snippet": snippet_elem.get_text(strip=True) if snippet_elem else "",
                        "source": "duckduckgo"
                    })
            
            logger.info(f"Found {len(results)} DuckDuckGo results for: {query}")
            return results
            
        except requests.RequestException as e:
            logger.error(f"DuckDuckGo search failed: {e}")
            raise Exception(f"Search failed: {e}")
    
    def _scrape_url(self, url: str, extract_text: bool = True, 
                   get_links: bool = False) -> Dict[str, Any]:
        """Scrape content from a URL.
        
        Args:
            url: URL to scrape
            extract_text: Extract clean text content
            get_links: Extract all links
            
        Returns:
            Dictionary with scraped content
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            result = {
                "url": url,
                "title": "",
                "status_code": response.status_code,
                "content_type": response.headers.get('content-type', ''),
            }
            
            # Extract title
            title_tag = soup.find('title')
            if title_tag:
                result["title"] = title_tag.get_text(strip=True)
            
            # Extract text content if requested
            if extract_text:
                result["text"] = self._extract_text_from_soup(soup)
            
            # Extract links if requested
            if get_links:
                result["links"] = self._extract_links_from_soup(soup, url)
            
            # Store raw HTML for further processing if needed
            result["html"] = response.text
            
            logger.info(f"Scraped content from: {url}")
            return result
            
        except requests.RequestException as e:
            logger.error(f"Failed to scrape {url}: {e}")
            raise Exception(f"Scraping failed: {e}")
    
    def _extract_text(self, html: str) -> str:
        """Extract clean text from HTML.
        
        Args:
            html: HTML content
            
        Returns:
            Clean text content
        """
        soup = BeautifulSoup(html, 'html.parser')
        return self._extract_text_from_soup(soup)
    
    def _extract_text_from_soup(self, soup: BeautifulSoup) -> str:
        """Extract clean text from BeautifulSoup object.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Clean text content
        """
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def _get_links(self, html: str, base_url: str = "") -> List[Dict[str, str]]:
        """Extract all links from HTML.
        
        Args:
            html: HTML content
            base_url: Base URL for relative links
            
        Returns:
            List of links with text and URLs
        """
        soup = BeautifulSoup(html, 'html.parser')
        return self._extract_links_from_soup(soup, base_url)
    
    def _extract_links_from_soup(self, soup: BeautifulSoup, base_url: str = "") -> List[Dict[str, str]]:
        """Extract links from BeautifulSoup object.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for relative links
            
        Returns:
            List of links
        """
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            text = link.get_text(strip=True)
            
            # Handle relative URLs
            if base_url and href.startswith('/'):
                from urllib.parse import urljoin
                href = urljoin(base_url, href)
            
            links.append({
                "text": text,
                "url": href
            })
        
        return links


# Convenience functions for direct use
def search_web(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """Search the web for information."""
    tool = WebSearchTool()
    result = tool.run("search", query=query, num_results=num_results)
    if result["success"]:
        return result["result"]
    raise Exception(result["error"])


def scrape_url(url: str) -> Dict[str, Any]:
    """Scrape content from a URL."""
    tool = WebSearchTool()
    result = tool.run("scrape", url=url)
    if result["success"]:
        return result["result"]
    raise Exception(result["error"])
