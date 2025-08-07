"""Tests for agent functionality."""

import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.researcher import ResearcherAgent
from agents.developer import DeveloperAgent
from memory.json_memory import JSONMemory
from tools.file_tool import FileTool


class TestAgentBase(unittest.TestCase):
    """Test cases for agent base functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = JSONMemory("test")
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_agent_initialization(self):
        """Test agent initialization."""
        agent = ResearcherAgent(memory=self.memory)
        
        self.assertEqual(agent.name, "Researcher")
        self.assertEqual(agent.role, "Research Specialist")
        self.assertIsNotNone(agent.agent_id)
        self.assertIsNotNone(agent.memory)
        self.assertTrue(len(agent.tools) > 0)
    
    def test_session_management(self):
        """Test session start and end."""
        agent = ResearcherAgent(memory=self.memory)
        
        # Test session start
        session_id = agent.start_session()
        self.assertIsNotNone(session_id)
        self.assertEqual(agent.current_session_id, session_id)
        
        # Test session end
        agent.end_session()
        self.assertIsNone(agent.current_session_id)
    
    def test_tool_management(self):
        """Test adding and removing tools."""
        agent = ResearcherAgent(memory=self.memory)
        initial_tool_count = len(agent.tools)
        
        # Test adding tool
        new_tool = FileTool()
        agent.add_tool(new_tool)
        self.assertEqual(len(agent.tools), initial_tool_count + 1)
        
        # Test getting tool
        tool = agent.get_tool("file_tool")
        self.assertIsNotNone(tool)
        self.assertEqual(tool.name, "file_tool")
        
        # Test removing tool
        success = agent.remove_tool("file_tool")
        self.assertTrue(success)
        self.assertIsNone(agent.get_tool("file_tool"))
    
    def test_memory_operations(self):
        """Test memory store and recall."""
        agent = ResearcherAgent(memory=self.memory)
        agent.start_session()
        
        # Test storing memory
        memory_id = agent.remember("Test content", {"test": True})
        self.assertIsNotNone(memory_id)
        
        # Test recalling memory
        memories = agent.recall("Test")
        self.assertTrue(len(memories) > 0)
        self.assertEqual(memories[0].content, "Test content")
        
        agent.end_session()
    
    def test_agent_status(self):
        """Test getting agent status."""
        agent = ResearcherAgent(memory=self.memory)
        status = agent.get_status()
        
        self.assertIn("agent_id", status)
        self.assertIn("name", status)
        self.assertIn("role", status)
        self.assertIn("tools_count", status)
        self.assertIn("has_memory", status)
        self.assertTrue(status["has_memory"])


class TestResearcherAgent(unittest.TestCase):
    """Test cases for researcher agent."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = JSONMemory("test_researcher")
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_researcher_initialization(self):
        """Test researcher agent initialization."""
        agent = ResearcherAgent(memory=self.memory)
        
        self.assertEqual(agent.name, "Researcher")
        self.assertIn("web_search", [tool.name for tool in agent.tools])
        self.assertIn("file_tool", [tool.name for tool in agent.tools])
    
    @patch('tools.web_search_tool.WebSearchTool._search_serper')
    def test_research_execution_mock(self, mock_search):
        """Test research execution with mocked web search."""
        # Mock web search results
        mock_search.return_value = [
            {
                "title": "Test Result",
                "url": "https://example.com",
                "snippet": "This is a test result"
            }
        ]
        
        agent = ResearcherAgent(memory=self.memory)
        result = agent.research_topic("artificial intelligence", "basic")
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        self.assertIn("result", result)
    
    def test_fact_check_method(self):
        """Test fact-checking method."""
        agent = ResearcherAgent(memory=self.memory)
        
        # This will use manual research since we don't have real API keys
        result = agent.fact_check("Python is a programming language")
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
    
    def test_compare_topics_method(self):
        """Test topic comparison method."""
        agent = ResearcherAgent(memory=self.memory)
        
        result = agent.compare_topics("Python", "JavaScript")
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)


class TestDeveloperAgent(unittest.TestCase):
    """Test cases for developer agent."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = JSONMemory("test_developer")
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_developer_initialization(self):
        """Test developer agent initialization."""
        agent = DeveloperAgent(memory=self.memory)
        
        self.assertEqual(agent.name, "Developer")
        self.assertIn("file_tool", [tool.name for tool in agent.tools])
        self.assertIn("shell_tool", [tool.name for tool in agent.tools])
    
    def test_create_project_method(self):
        """Test project creation method."""
        agent = DeveloperAgent(memory=self.memory)
        
        result = agent.create_project("test_project", "cli_tool", "python")
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
    
    def test_code_review_method(self):
        """Test code review method."""
        agent = DeveloperAgent(memory=self.memory)
        
        result = agent.code_review("test_file.py")
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
    
    def test_write_tests_method(self):
        """Test test writing method."""
        agent = DeveloperAgent(memory=self.memory)
        
        result = agent.write_tests("test_module.py", "pytest")
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)


class TestAgentIntegration(unittest.TestCase):
    """Integration tests for agents working together."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = JSONMemory("test_integration")
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_shared_memory(self):
        """Test agents sharing memory."""
        researcher = ResearcherAgent(memory=self.memory)
        developer = DeveloperAgent(memory=self.memory)
        
        # Researcher stores information
        researcher.start_session("shared_session")
        researcher.remember("Found useful Python libraries: pandas, numpy")
        researcher.end_session()
        
        # Developer recalls the information
        developer.start_session("shared_session")
        memories = developer.recall("Python libraries")
        
        self.assertTrue(len(memories) > 0)
        self.assertIn("pandas", memories[0].content)
        
        developer.end_session()
    
    def test_multi_agent_workflow(self):
        """Test a workflow involving multiple agents."""
        researcher = ResearcherAgent(memory=self.memory)
        developer = DeveloperAgent(memory=self.memory)
        
        session_id = "workflow_session"
        
        # Step 1: Research
        researcher.start_session(session_id)
        research_result = researcher.research_topic("web scraping best practices")
        researcher.end_session()
        
        # Step 2: Development
        developer.start_session(session_id)
        dev_result = developer.create_project("web_scraper", "cli_tool", "python")
        developer.end_session()
        
        self.assertIsInstance(research_result, dict)
        self.assertIsInstance(dev_result, dict)


if __name__ == "__main__":
    unittest.main()
