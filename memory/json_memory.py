"""JSON-based memory implementation for simple file storage."""

import json
import uuid
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

from .memory_base import MemoryBase, MemoryEntry
from config.settings import get_settings

logger = logging.getLogger(__name__)


class JSONMemory(MemoryBase):
    """JSON-based memory implementation for simple file storage."""
    
    def __init__(self, collection_name: str = "default"):
        """Initialize JSON memory.
        
        Args:
            collection_name: Name for the memory collection (used as filename)
        """
        self.settings = get_settings()
        self.file_path = Path(self.settings.data_dir) / f"{collection_name}_memory.json"
        super().__init__(collection_name)
    
    def _setup(self) -> None:
        """Setup JSON memory file."""
        try:
            # Create data directory if it doesn't exist
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Initialize empty memory file if it doesn't exist
            if not self.file_path.exists():
                self._save_data({})
                logger.info(f"Created new memory file: {self.file_path}")
            else:
                logger.info(f"Using existing memory file: {self.file_path}")
                
        except Exception as e:
            logger.error(f"Failed to setup JSON memory: {e}")
            raise
    
    def _load_data(self) -> Dict[str, Dict[str, Any]]:
        """Load memory data from JSON file.
        
        Returns:
            Dictionary containing all memory entries
        """
        try:
            if self.file_path.exists():
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error(f"Failed to load memory data: {e}")
            return {}
    
    def _save_data(self, data: Dict[str, Dict[str, Any]]) -> None:
        """Save memory data to JSON file.
        
        Args:
            data: Dictionary containing all memory entries
        """
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            logger.error(f"Failed to save memory data: {e}")
            raise
    
    def _dict_to_entry(self, entry_id: str, data: Dict[str, Any]) -> MemoryEntry:
        """Convert dictionary data to MemoryEntry object.
        
        Args:
            entry_id: ID of the memory entry
            data: Dictionary containing entry data
            
        Returns:
            MemoryEntry object
        """
        return MemoryEntry(
            id=entry_id,
            content=data.get("content", ""),
            metadata=data.get("metadata", {}),
            timestamp=datetime.fromisoformat(data.get("timestamp", datetime.now().isoformat())),
            agent_id=data.get("agent_id"),
            session_id=data.get("session_id")
        )
    
    def _entry_to_dict(self, entry: MemoryEntry) -> Dict[str, Any]:
        """Convert MemoryEntry object to dictionary.
        
        Args:
            entry: MemoryEntry object
            
        Returns:
            Dictionary representation
        """
        return {
            "content": entry.content,
            "metadata": entry.metadata,
            "timestamp": entry.timestamp.isoformat(),
            "agent_id": entry.agent_id,
            "session_id": entry.session_id
        }
    
    def store(self, content: str, metadata: Optional[Dict[str, Any]] = None,
             agent_id: Optional[str] = None, session_id: Optional[str] = None) -> str:
        """Store content in JSON memory.
        
        Args:
            content: Text content to store
            metadata: Additional metadata
            agent_id: ID of the agent storing the memory
            session_id: Session ID for grouping
            
        Returns:
            ID of the stored memory entry
        """
        entry_id = str(uuid.uuid4())
        
        entry = MemoryEntry(
            id=entry_id,
            content=content,
            metadata=metadata or {},
            timestamp=datetime.now(),
            agent_id=agent_id,
            session_id=session_id
        )
        
        try:
            # Load existing data
            data = self._load_data()
            
            # Add new entry
            data[entry_id] = self._entry_to_dict(entry)
            
            # Save updated data
            self._save_data(data)
            
            logger.debug(f"Stored memory entry: {entry_id}")
            return entry_id
            
        except Exception as e:
            logger.error(f"Failed to store memory entry: {e}")
            raise
    
    def retrieve(self, query: str, limit: int = 5,
                agent_id: Optional[str] = None,
                session_id: Optional[str] = None) -> List[MemoryEntry]:
        """Retrieve relevant memories using simple text search.
        
        Args:
            query: Search query (simple text matching)
            limit: Maximum number of results
            agent_id: Filter by agent ID
            session_id: Filter by session ID
            
        Returns:
            List of relevant memory entries
        """
        try:
            data = self._load_data()
            entries = []
            
            query_lower = query.lower()
            
            for entry_id, entry_data in data.items():
                # Apply filters
                if agent_id and entry_data.get("agent_id") != agent_id:
                    continue
                if session_id and entry_data.get("session_id") != session_id:
                    continue
                
                # Simple text search in content
                content_lower = entry_data.get("content", "").lower()
                if query_lower in content_lower:
                    entry = self._dict_to_entry(entry_id, entry_data)
                    entries.append(entry)
            
            # Sort by timestamp (most recent first) and limit results
            entries.sort(key=lambda x: x.timestamp, reverse=True)
            
            logger.debug(f"Retrieved {len(entries[:limit])} memory entries for query: {query}")
            return entries[:limit]
            
        except Exception as e:
            logger.error(f"Failed to retrieve memories: {e}")
            return []
    
    def get_by_id(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get a specific memory entry by ID.
        
        Args:
            entry_id: ID of the memory entry
            
        Returns:
            Memory entry if found, None otherwise
        """
        try:
            data = self._load_data()
            
            if entry_id in data:
                return self._dict_to_entry(entry_id, data[entry_id])
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get memory entry {entry_id}: {e}")
            return None
    
    def update(self, entry_id: str, content: Optional[str] = None,
              metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Update an existing memory entry.
        
        Args:
            entry_id: ID of the entry to update
            content: New content
            metadata: New metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            data = self._load_data()
            
            if entry_id not in data:
                return False
            
            # Update fields
            if content is not None:
                data[entry_id]["content"] = content
            if metadata is not None:
                data[entry_id]["metadata"].update(metadata)
            
            # Update timestamp
            data[entry_id]["timestamp"] = datetime.now().isoformat()
            
            # Save updated data
            self._save_data(data)
            
            logger.debug(f"Updated memory entry: {entry_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update memory entry {entry_id}: {e}")
            return False
    
    def delete(self, entry_id: str) -> bool:
        """Delete a memory entry.
        
        Args:
            entry_id: ID of the entry to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            data = self._load_data()
            
            if entry_id in data:
                del data[entry_id]
                self._save_data(data)
                logger.debug(f"Deleted memory entry: {entry_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to delete memory entry {entry_id}: {e}")
            return False
    
    def clear(self, agent_id: Optional[str] = None,
             session_id: Optional[str] = None) -> int:
        """Clear memory entries.
        
        Args:
            agent_id: Clear entries for specific agent
            session_id: Clear entries for specific session
            
        Returns:
            Number of entries deleted
        """
        try:
            data = self._load_data()
            original_count = len(data)
            
            if agent_id or session_id:
                # Filter deletion
                to_delete = []
                for entry_id, entry_data in data.items():
                    should_delete = True
                    if agent_id and entry_data.get("agent_id") != agent_id:
                        should_delete = False
                    if session_id and entry_data.get("session_id") != session_id:
                        should_delete = False
                    
                    if should_delete:
                        to_delete.append(entry_id)
                
                for entry_id in to_delete:
                    del data[entry_id]
            else:
                # Clear all
                data = {}
            
            self._save_data(data)
            deleted_count = original_count - len(data)
            
            logger.info(f"Cleared {deleted_count} memory entries")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Failed to clear memory: {e}")
            return 0
    
    def get_session_history(self, session_id: str) -> List[MemoryEntry]:
        """Get all memories for a specific session.
        
        Args:
            session_id: Session ID
            
        Returns:
            List of memory entries for the session
        """
        try:
            data = self._load_data()
            entries = []
            
            for entry_id, entry_data in data.items():
                if entry_data.get("session_id") == session_id:
                    entry = self._dict_to_entry(entry_id, entry_data)
                    entries.append(entry)
            
            # Sort by timestamp
            entries.sort(key=lambda x: x.timestamp)
            return entries
            
        except Exception as e:
            logger.error(f"Failed to get session history for {session_id}: {e}")
            return []
    
    def get_agent_memories(self, agent_id: str, limit: Optional[int] = None) -> List[MemoryEntry]:
        """Get all memories for a specific agent.
        
        Args:
            agent_id: Agent ID
            limit: Maximum number of entries
            
        Returns:
            List of memory entries for the agent
        """
        try:
            data = self._load_data()
            entries = []
            
            for entry_id, entry_data in data.items():
                if entry_data.get("agent_id") == agent_id:
                    entry = self._dict_to_entry(entry_id, entry_data)
                    entries.append(entry)
            
            # Sort by timestamp (most recent first)
            entries.sort(key=lambda x: x.timestamp, reverse=True)
            
            if limit:
                entries = entries[:limit]
            
            return entries
            
        except Exception as e:
            logger.error(f"Failed to get agent memories for {agent_id}: {e}")
            return []
