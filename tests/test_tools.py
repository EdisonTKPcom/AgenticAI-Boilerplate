"""Tests for tool functionality."""

import unittest
import tempfile
import shutil
import os
from pathlib import Path
from unittest.mock import Mock, patch
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.file_tool import FileTool
from tools.shell_tool import ShellTool
from tools.web_search_tool import WebSearchTool


class TestFileTool(unittest.TestCase):
    """Test cases for file tool."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.file_tool = FileTool(base_path=self.temp_dir)
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_file_tool_initialization(self):
        """Test file tool initialization."""
        self.assertEqual(self.file_tool.name, "file_tool")
        self.assertIn("read", self.file_tool.description.lower())
    
    def test_write_and_read_file(self):
        """Test writing and reading files."""
        test_content = "Hello, World!"
        test_file = "test.txt"
        
        # Test writing
        write_result = self.file_tool.run("write", path=test_file, content=test_content)
        self.assertTrue(write_result["success"])
        
        # Test reading
        read_result = self.file_tool.run("read", path=test_file)
        self.assertTrue(read_result["success"])
        self.assertEqual(read_result["result"], test_content)
    
    def test_file_exists(self):
        """Test file existence check."""
        test_file = "exists_test.txt"
        
        # File should not exist initially
        exists_result = self.file_tool.run("exists", path=test_file)
        self.assertTrue(exists_result["success"])
        self.assertFalse(exists_result["result"])
        
        # Create file
        self.file_tool.run("write", path=test_file, content="test")
        
        # File should exist now
        exists_result = self.file_tool.run("exists", path=test_file)
        self.assertTrue(exists_result["success"])
        self.assertTrue(exists_result["result"])
    
    def test_list_directory(self):
        """Test directory listing."""
        # Create some test files
        self.file_tool.run("write", path="file1.txt", content="content1")
        self.file_tool.run("write", path="file2.txt", content="content2")
        
        # List directory
        list_result = self.file_tool.run("list", path=".")
        self.assertTrue(list_result["success"])
        
        files = list_result["result"]
        file_names = [f["name"] for f in files]
        self.assertIn("file1.txt", file_names)
        self.assertIn("file2.txt", file_names)
    
    def test_create_directory(self):
        """Test directory creation."""
        test_dir = "test_directory"
        
        create_result = self.file_tool.run("create_dir", path=test_dir)
        self.assertTrue(create_result["success"])
        
        # Check if directory exists
        dir_path = Path(self.temp_dir) / test_dir
        self.assertTrue(dir_path.exists())
        self.assertTrue(dir_path.is_dir())
    
    def test_delete_file(self):
        """Test file deletion."""
        test_file = "to_delete.txt"
        
        # Create file
        self.file_tool.run("write", path=test_file, content="delete me")
        
        # Delete file
        delete_result = self.file_tool.run("delete", path=test_file)
        self.assertTrue(delete_result["success"])
        
        # Check file doesn't exist
        exists_result = self.file_tool.run("exists", path=test_file)
        self.assertFalse(exists_result["result"])
    
    def test_search_files(self):
        """Test file search functionality."""
        # Create test files
        self.file_tool.run("write", path="test_search.txt", content="searchable content")
        self.file_tool.run("write", path="other.txt", content="different content")
        
        # Search by name
        search_result = self.file_tool.run("search", pattern="search", path=".")
        self.assertTrue(search_result["success"])
        
        found_files = search_result["result"]
        self.assertGreater(len(found_files), 0)
    
    def test_invalid_action(self):
        """Test handling of invalid actions."""
        result = self.file_tool.run("invalid_action")
        self.assertFalse(result["success"])
        self.assertIn("error", result)


class TestShellTool(unittest.TestCase):
    """Test cases for shell tool."""
    
    def setUp(self):
        """Set up test environment."""
        self.shell_tool = ShellTool()
    
    def test_shell_tool_initialization(self):
        """Test shell tool initialization."""
        self.assertEqual(self.shell_tool.name, "shell_tool")
        self.assertIn("execute", self.shell_tool.description.lower())
    
    def test_simple_command(self):
        """Test executing a simple command."""
        # Use a universally available command
        if os.name == 'nt':  # Windows
            command = "echo Hello"
        else:  # Unix-like
            command = "echo Hello"
        
        result = self.shell_tool.run("execute", command=command)
        self.assertTrue(result["success"])
        
        execution_result = result["result"]
        self.assertEqual(execution_result["return_code"], 0)
        self.assertIn("Hello", execution_result["stdout"])
    
    def test_command_with_output(self):
        """Test command that produces output."""
        if os.name == 'nt':  # Windows
            command = "echo Testing output"
        else:  # Unix-like
            command = "echo 'Testing output'"
        
        result = self.shell_tool.run("execute", command=command)
        self.assertTrue(result["success"])
        
        execution_result = result["result"]
        self.assertIn("Testing output", execution_result["stdout"])
    
    def test_invalid_command(self):
        """Test handling of invalid commands."""
        result = self.shell_tool.run("execute", command="nonexistent_command_12345")
        self.assertTrue(result["success"])  # Tool runs successfully
        
        execution_result = result["result"]
        self.assertNotEqual(execution_result["return_code"], 0)  # But command fails
    
    def test_disallowed_command(self):
        """Test handling of disallowed commands."""
        # Create tool with restricted commands
        restricted_tool = ShellTool(allowed_commands=["echo"])
        
        result = restricted_tool.run("execute", command="rm -rf /")
        self.assertFalse(result["success"])
        self.assertIn("not allowed", result["error"])
    
    def test_get_environment(self):
        """Test getting environment variables."""
        result = self.shell_tool.run("get_env", var_name="PATH")
        self.assertTrue(result["success"])
        self.assertIsInstance(result["result"], str)
    
    def test_set_environment(self):
        """Test setting environment variables."""
        result = self.shell_tool.run("set_env", var_name="TEST_VAR", value="test_value")
        self.assertTrue(result["success"])
        
        # Check if variable was set
        self.assertEqual(os.environ.get("TEST_VAR"), "test_value")


class TestWebSearchTool(unittest.TestCase):
    """Test cases for web search tool."""
    
    def setUp(self):
        """Set up test environment."""
        self.web_tool = WebSearchTool()
    
    def test_web_tool_initialization(self):
        """Test web search tool initialization."""
        self.assertEqual(self.web_tool.name, "web_search")
        self.assertIn("search", self.web_tool.description.lower())
    
    @patch('requests.Session.get')
    def test_scrape_url_mock(self, mock_get):
        """Test URL scraping with mocked response."""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {'content-type': 'text/html'}
        mock_response.text = '''
        <html>
            <head><title>Test Page</title></head>
            <body>
                <h1>Test Content</h1>
                <p>This is test content for scraping.</p>
            </body>
        </html>
        '''
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.web_tool.run("scrape", url="https://example.com")
        self.assertTrue(result["success"])
        
        scrape_result = result["result"]
        self.assertEqual(scrape_result["title"], "Test Page")
        self.assertIn("Test Content", scrape_result["text"])
    
    @patch('requests.Session.post')
    def test_search_serper_mock(self, mock_post):
        """Test Serper search with mocked response."""
        # Mock Serper API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "organic": [
                {
                    "title": "Test Result 1",
                    "link": "https://example1.com",
                    "snippet": "This is test result 1"
                },
                {
                    "title": "Test Result 2",
                    "link": "https://example2.com",
                    "snippet": "This is test result 2"
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        # Mock settings to have a fake API key
        with patch('tools.web_search_tool.get_settings') as mock_settings:
            mock_settings.return_value.serper_api_key = "fake_key"
            
            result = self.web_tool.run("search", query="test query", num_results=2)
            self.assertTrue(result["success"])
            
            search_results = result["result"]
            self.assertEqual(len(search_results), 2)
            self.assertEqual(search_results[0]["title"], "Test Result 1")
    
    def test_extract_text(self):
        """Test text extraction from HTML."""
        html_content = '''
        <html>
            <head><title>Test</title></head>
            <body>
                <h1>Main Title</h1>
                <p>First paragraph with content.</p>
                <script>console.log("ignore this");</script>
                <p>Second paragraph.</p>
            </body>
        </html>
        '''
        
        result = self.web_tool.run("extract_text", html=html_content)
        self.assertTrue(result["success"])
        
        text = result["result"]
        self.assertIn("Main Title", text)
        self.assertIn("First paragraph", text)
        self.assertNotIn("ignore this", text)  # Script content should be removed
    
    def test_get_links(self):
        """Test link extraction from HTML."""
        html_content = '''
        <html>
            <body>
                <a href="https://example.com">Example Link</a>
                <a href="/relative">Relative Link</a>
                <a href="mailto:test@example.com">Email Link</a>
            </body>
        </html>
        '''
        
        result = self.web_tool.run("get_links", html=html_content, base_url="https://test.com")
        self.assertTrue(result["success"])
        
        links = result["result"]
        self.assertGreater(len(links), 0)
        
        # Check if links are properly extracted
        link_urls = [link["url"] for link in links]
        self.assertIn("https://example.com", link_urls)
        self.assertIn("https://test.com/relative", link_urls)  # Relative URL should be resolved
    
    def test_search_without_api_key(self):
        """Test search behavior without API key."""
        # Mock settings without API key
        with patch('tools.web_search_tool.get_settings') as mock_settings:
            mock_settings.return_value.serper_api_key = None
            
            result = self.web_tool.run("search", query="test", search_engine="serper")
            self.assertFalse(result["success"])
            self.assertIn("API key", result["error"])


class TestToolIntegration(unittest.TestCase):
    """Integration tests for tools working together."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.file_tool = FileTool(base_path=self.temp_dir)
        self.shell_tool = ShellTool()
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_file_and_shell_integration(self):
        """Test file and shell tools working together."""
        # Create a file using file tool
        script_content = 'echo "Hello from script"'
        if os.name != 'nt':  # Unix-like systems
            script_content = '#!/bin/bash\n' + script_content
        
        write_result = self.file_tool.run("write", path="test_script.sh", content=script_content)
        self.assertTrue(write_result["success"])
        
        # Make it executable (Unix-like systems only)
        if os.name != 'nt':
            chmod_result = self.shell_tool.run("execute", command=f"chmod +x {self.temp_dir}/test_script.sh")
            self.assertTrue(chmod_result["success"])
    
    def test_tool_error_handling(self):
        """Test error handling across different tools."""
        tools = [self.file_tool, self.shell_tool]
        
        for tool in tools:
            # Test invalid action
            result = tool.run("nonexistent_action")
            self.assertFalse(result["success"])
            self.assertIn("error", result)
            self.assertEqual(result["tool_name"], tool.name)


if __name__ == "__main__":
    unittest.main()
