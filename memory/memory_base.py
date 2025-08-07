"""Base memory interface for agent memory management."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel


class MemoryEntry(BaseModel):
    """Represents a single memory entry."""
    
    id: str
    content: str
    metadata: Dict[str, Any] = {}
    timestamp: datetime = datetime.now()
    agent_id: Optional[str] = None
    session_id: Optional[str] = None
    
    class Config:
        """Pydantic configuration."""
        arbitrary_types_allowed = True


class MemoryBase(ABC):
    """Abstract base class for memory implementations."""
    
    def __init__(self, collection_name: str = "default"):
        """Initialize the memory system.
        
        Args:
            collection_name: Name of the memory collection/namespace
        """
        self.collection_name = collection_name
        self._setup()
    
    @abstractmethod
    def _setup(self) -> None:
        """Setup the memory system (create collections, load data, etc.)."""
        pass
    
    @abstractmethod
    def store(self, content: str, metadata: Optional[Dict[str, Any]] = None,
             agent_id: Optional[str] = None, session_id: Optional[str] = None) -> str:
        """Store a memory entry.
        
        Args:
            content: The content to store
            metadata: Additional metadata for the entry
            agent_id: ID of the agent storing the memory
            session_id: Session ID for grouping related memories
            
        Returns:
            The ID of the stored memory entry
        """
        pass
    
    @abstractmethod
    def retrieve(self, query: str, limit: int = 5, 
                agent_id: Optional[str] = None,
                session_id: Optional[str] = None) -> List[MemoryEntry]:
        """Retrieve relevant memory entries.
        
        Args:
            query: Search query
            limit: Maximum number of entries to return
            agent_id: Filter by agent ID
            session_id: Filter by session ID
            
        Returns:
            List of relevant memory entries
        """
        pass
    
    @abstractmethod
    def get_by_id(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get a specific memory entry by ID.
        
        Args:
            entry_id: ID of the memory entry
            
        Returns:
            The memory entry if found, None otherwise
        """
        pass
    
    @abstractmethod
    def update(self, entry_id: str, content: Optional[str] = None,
              metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Update an existing memory entry.
        
        Args:
            entry_id: ID of the entry to update
            content: New content (if provided)
            metadata: New metadata (if provided)
            
        Returns:
            True if update was successful, False otherwise
        """
        pass
    
    @abstractmethod
    def delete(self, entry_id: str) -> bool:
        """Delete a memory entry.
        
        Args:
            entry_id: ID of the entry to delete
            
        Returns:
            True if deletion was successful, False otherwise
        """
        pass
    
    @abstractmethod
    def clear(self, agent_id: Optional[str] = None,
             session_id: Optional[str] = None) -> int:
        """Clear memory entries.
        
        Args:
            agent_id: Clear entries for specific agent (if provided)
            session_id: Clear entries for specific session (if provided)
            
        Returns:
            Number of entries deleted
        """
        pass
    
    @abstractmethod
    def get_session_history(self, session_id: str) -> List[MemoryEntry]:
        """Get all memories for a specific session.
        
        Args:
            session_id: Session ID to retrieve
            
        Returns:
            List of memory entries for the session
        """
        pass
    
    @abstractmethod
    def get_agent_memories(self, agent_id: str, limit: Optional[int] = None) -> List[MemoryEntry]:
        """Get all memories for a specific agent.
        
        Args:
            agent_id: Agent ID to retrieve
            limit: Maximum number of entries to return
            
        Returns:
            List of memory entries for the agent
        """
        pass
