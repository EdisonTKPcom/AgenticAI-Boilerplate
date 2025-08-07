"""Tests for memory functionality."""

import unittest
import tempfile
import shutil
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from memory.json_memory import JSONMemory
from memory.memory_base import MemoryEntry
import uuid
from datetime import datetime

try:
    from memory.vector_memory import VectorMemory
    VECTOR_MEMORY_AVAILABLE = True
except ImportError:
    VECTOR_MEMORY_AVAILABLE = False


class TestJSONMemory(unittest.TestCase):
    """Test cases for JSON memory implementation."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = JSONMemory("test_json")
        
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_memory_initialization(self):
        """Test memory initialization."""
        self.assertEqual(self.memory.collection_name, "test_json")
        self.assertIsNotNone(self.memory.file_path)
    
    def test_store_and_retrieve(self):
        """Test storing and retrieving memories."""
        content = "This is a test memory"
        metadata = {"type": "test", "category": "unit_test"}
        agent_id = "test_agent"
        session_id = "test_session"
        
        # Store memory
        memory_id = self.memory.store(
            content=content,
            metadata=metadata,
            agent_id=agent_id,
            session_id=session_id
        )
        
        self.assertIsNotNone(memory_id)
        
        # Retrieve memory by ID
        retrieved = self.memory.get_by_id(memory_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.content, content)
        self.assertEqual(retrieved.agent_id, agent_id)
        self.assertEqual(retrieved.session_id, session_id)
        self.assertEqual(retrieved.metadata["type"], "test")
    
    def test_search_memories(self):
        """Test searching memories by content."""
        # Store multiple memories
        self.memory.store("Python programming tutorial", {"topic": "python"})
        self.memory.store("JavaScript web development", {"topic": "javascript"})
        self.memory.store("Machine learning with Python", {"topic": "ml"})
        
        # Search for Python-related content
        results = self.memory.retrieve("Python", limit=5)
        
        self.assertGreater(len(results), 0)
        
        # Check that results contain Python-related content
        python_results = [r for r in results if "python" in r.content.lower()]
        self.assertGreater(len(python_results), 0)
    
    def test_update_memory(self):
        """Test updating existing memories."""
        content = "Original content"
        memory_id = self.memory.store(content, {"version": 1})
        
        # Update content
        success = self.memory.update(
            memory_id,
            content="Updated content",
            metadata={"version": 2}
        )
        
        self.assertTrue(success)
        
        # Verify update
        updated = self.memory.get_by_id(memory_id)
        self.assertEqual(updated.content, "Updated content")
        self.assertEqual(updated.metadata["version"], 2)
    
    def test_delete_memory(self):
        """Test deleting memories."""
        memory_id = self.memory.store("Memory to delete")
        
        # Verify memory exists
        self.assertIsNotNone(self.memory.get_by_id(memory_id))
        
        # Delete memory
        success = self.memory.delete(memory_id)
        self.assertTrue(success)
        
        # Verify memory is deleted
        self.assertIsNone(self.memory.get_by_id(memory_id))
    
    def test_session_history(self):
        """Test retrieving session history."""
        session_id = "test_session_123"
        
        # Store memories in the same session
        self.memory.store("First memory", session_id=session_id)
        self.memory.store("Second memory", session_id=session_id)
        self.memory.store("Third memory", session_id="other_session")
        
        # Get session history
        history = self.memory.get_session_history(session_id)
        
        self.assertEqual(len(history), 2)
        contents = [h.content for h in history]
        self.assertIn("First memory", contents)
        self.assertIn("Second memory", contents)
        self.assertNotIn("Third memory", contents)
    
    def test_agent_memories(self):
        """Test retrieving agent-specific memories."""
        agent_id = "test_agent_456"
        
        # Store memories for specific agent
        self.memory.store("Agent memory 1", agent_id=agent_id)
        self.memory.store("Agent memory 2", agent_id=agent_id)
        self.memory.store("Other agent memory", agent_id="other_agent")
        
        # Get agent memories
        agent_memories = self.memory.get_agent_memories(agent_id)
        
        self.assertEqual(len(agent_memories), 2)
        contents = [m.content for m in agent_memories]
        self.assertIn("Agent memory 1", contents)
        self.assertIn("Agent memory 2", contents)
        self.assertNotIn("Other agent memory", contents)
    
    def test_clear_memories(self):
        """Test clearing memories."""
        # Store test memories
        self.memory.store("Memory 1", agent_id="agent1")
        self.memory.store("Memory 2", agent_id="agent2")
        self.memory.store("Memory 3", agent_id="agent1")
        
        # Clear memories for specific agent
        cleared_count = self.memory.clear(agent_id="agent1")
        self.assertEqual(cleared_count, 2)
        
        # Verify only agent1 memories were cleared
        agent1_memories = self.memory.get_agent_memories("agent1")
        agent2_memories = self.memory.get_agent_memories("agent2")
        
        self.assertEqual(len(agent1_memories), 0)
        self.assertEqual(len(agent2_memories), 1)


@unittest.skipUnless(VECTOR_MEMORY_AVAILABLE, "Vector memory not available")
class TestVectorMemory(unittest.TestCase):
    """Test cases for vector memory implementation."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        try:
            self.memory = VectorMemory("test_vector")
        except Exception as e:
            self.skipTest(f"Could not initialize vector memory: {e}")
        
    def tearDown(self):
        """Clean up test environment."""
        if hasattr(self, 'memory') and self.memory:
            try:
                self.memory.clear()
            except:
                pass
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_vector_memory_initialization(self):
        """Test vector memory initialization."""
        self.assertEqual(self.memory.collection_name, "test_vector")
        self.assertIsNotNone(self.memory.collection)
    
    def test_semantic_search(self):
        """Test semantic search capabilities."""
        # Store semantically related content
        self.memory.store("Dogs are loyal pets that love to play fetch")
        self.memory.store("Cats are independent animals that enjoy sleeping")
        self.memory.store("Programming in Python is fun and easy")
        self.memory.store("Machine learning algorithms can predict outcomes")
        
        # Search for pet-related content
        results = self.memory.retrieve("animals pets", limit=3)
        
        self.assertGreater(len(results), 0)
        
        # Results should prioritize pet-related content
        pet_results = [r for r in results if any(word in r.content.lower() 
                      for word in ["dogs", "cats", "pets", "animals"])]
        self.assertGreater(len(pet_results), 0)
    
    def test_vector_store_and_retrieve(self):
        """Test basic store and retrieve operations."""
        content = "Vector memory test content"
        metadata = {"test": True}
        
        memory_id = self.memory.store(content, metadata)
        self.assertIsNotNone(memory_id)
        
        # Retrieve by ID
        retrieved = self.memory.get_by_id(memory_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.content, content)
    
    def test_vector_filtering(self):
        """Test filtering by agent and session."""
        agent1_id = "vector_agent1"
        agent2_id = "vector_agent2"
        session1_id = "vector_session1"
        
        # Store memories with different agents/sessions
        self.memory.store("Agent 1 content", agent_id=agent1_id, session_id=session1_id)
        self.memory.store("Agent 2 content", agent_id=agent2_id, session_id=session1_id)
        
        # Retrieve filtered by agent
        agent1_results = self.memory.retrieve("content", agent_id=agent1_id)
        self.assertEqual(len(agent1_results), 1)
        self.assertEqual(agent1_results[0].agent_id, agent1_id)
        
        # Retrieve filtered by session
        session_results = self.memory.retrieve("content", session_id=session1_id)
        self.assertEqual(len(session_results), 2)


class TestMemoryEntry(unittest.TestCase):
    """Test cases for MemoryEntry model."""
    
    def test_memory_entry_creation(self):
        """Test creating memory entries."""
        entry_id = str(uuid.uuid4())
        content = "Test memory content"
        metadata = {"type": "test"}
        timestamp = datetime.now()
        
        entry = MemoryEntry(
            id=entry_id,
            content=content,
            metadata=metadata,
            timestamp=timestamp,
            agent_id="test_agent",
            session_id="test_session"
        )
        
        self.assertEqual(entry.id, entry_id)
        self.assertEqual(entry.content, content)
        self.assertEqual(entry.metadata, metadata)
        self.assertEqual(entry.timestamp, timestamp)
        self.assertEqual(entry.agent_id, "test_agent")
        self.assertEqual(entry.session_id, "test_session")
    
    def test_memory_entry_defaults(self):
        """Test memory entry with default values."""
        entry = MemoryEntry(
            id="test_id",
            content="test content"
        )
        
        self.assertEqual(entry.id, "test_id")
        self.assertEqual(entry.content, "test content")
        self.assertEqual(entry.metadata, {})
        self.assertIsNotNone(entry.timestamp)
        self.assertIsNone(entry.agent_id)
        self.assertIsNone(entry.session_id)


class TestMemoryIntegration(unittest.TestCase):
    """Integration tests for memory systems."""
    
    def setUp(self):
        """Set up test environment."""
        self.json_memory = JSONMemory("integration_json")
        if VECTOR_MEMORY_AVAILABLE:
            try:
                self.vector_memory = VectorMemory("integration_vector")
            except:
                self.vector_memory = None
        else:
            self.vector_memory = None
        
    def tearDown(self):
        """Clean up test environment."""
        try:
            self.json_memory.clear()
            if self.vector_memory:
                self.vector_memory.clear()
        except:
            pass
    
    def test_memory_consistency(self):
        """Test consistency across different memory implementations."""
        memories = [self.json_memory]
        if self.vector_memory:
            memories.append(self.vector_memory)
        
        for memory in memories:
            # Test basic operations
            content = f"Test content for {type(memory).__name__}"
            
            # Store
            memory_id = memory.store(content, {"test": True})
            self.assertIsNotNone(memory_id)
            
            # Retrieve
            retrieved = memory.get_by_id(memory_id)
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.content, content)
            
            # Update
            success = memory.update(memory_id, content="Updated content")
            self.assertTrue(success)
            
            # Delete
            success = memory.delete(memory_id)
            self.assertTrue(success)
            
            # Verify deletion
            self.assertIsNone(memory.get_by_id(memory_id))
    
    def test_memory_performance(self):
        """Test basic performance characteristics."""
        memory = self.json_memory
        
        # Store multiple memories
        memory_ids = []
        for i in range(10):
            memory_id = memory.store(f"Performance test content {i}")
            memory_ids.append(memory_id)
        
        # Retrieve all
        for memory_id in memory_ids:
            retrieved = memory.get_by_id(memory_id)
            self.assertIsNotNone(retrieved)
        
        # Search
        results = memory.retrieve("Performance", limit=5)
        self.assertGreater(len(results), 0)
        
        # Clean up
        for memory_id in memory_ids:
            memory.delete(memory_id)


if __name__ == "__main__":
    unittest.main()
