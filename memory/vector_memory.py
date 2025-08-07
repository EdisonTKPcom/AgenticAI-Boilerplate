"""Vector-based memory implementation using ChromaDB."""

import uuid
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
except ImportError:
    chromadb = None

from .memory_base import MemoryBase, MemoryEntry
from config.settings import get_settings

logger = logging.getLogger(__name__)


class VectorMemory(MemoryBase):
    """Vector-based memory using ChromaDB for semantic search capabilities."""
    
    def __init__(self, collection_name: str = "agent_memory"):
        """Initialize vector memory with ChromaDB.
        
        Args:
            collection_name: Name of the ChromaDB collection
        """
        if chromadb is None:
            raise ImportError("ChromaDB is required for VectorMemory. Install with: pip install chromadb")
        
        self.settings = get_settings()
        super().__init__(collection_name)
    
    def _setup(self) -> None:
        """Setup ChromaDB client and collection."""
        try:
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=self.settings.chroma_persist_directory,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "Agent memory storage"}
            )
            
            logger.info(f"Initialized vector memory with collection: {self.collection_name}")
            
        except Exception as e:
            logger.error(f"Failed to setup vector memory: {e}")
            raise
    
    def store(self, content: str, metadata: Optional[Dict[str, Any]] = None,
             agent_id: Optional[str] = None, session_id: Optional[str] = None) -> str:
        """Store content in vector memory.
        
        Args:
            content: Text content to store
            metadata: Additional metadata
            agent_id: ID of the agent storing the memory
            session_id: Session ID for grouping
            
        Returns:
            ID of the stored memory entry
        """
        entry_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        # Prepare metadata
        entry_metadata = {
            "timestamp": timestamp,
            "agent_id": agent_id or "unknown",
            "session_id": session_id or "default",
            **(metadata or {})
        }
        
        try:
            # Store in ChromaDB
            self.collection.add(
                documents=[content],
                metadatas=[entry_metadata],
                ids=[entry_id]
            )
            
            logger.debug(f"Stored memory entry: {entry_id}")
            return entry_id
            
        except Exception as e:
            logger.error(f"Failed to store memory entry: {e}")
            raise
    
    def retrieve(self, query: str, limit: int = 5,
                agent_id: Optional[str] = None,
                session_id: Optional[str] = None) -> List[MemoryEntry]:
        """Retrieve relevant memories using semantic search.
        
        Args:
            query: Search query
            limit: Maximum number of results
            agent_id: Filter by agent ID
            session_id: Filter by session ID
            
        Returns:
            List of relevant memory entries
        """
        try:
            # Build where clause for filtering
            where_clause = {}
            if agent_id:
                where_clause["agent_id"] = agent_id
            if session_id:
                where_clause["session_id"] = session_id
            
            # Query ChromaDB
            results = self.collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause if where_clause else None
            )
            
            # Convert to MemoryEntry objects
            entries = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    metadata = results["metadatas"][0][i] if results["metadatas"] and results["metadatas"][0] else {}
                    entry_id = results["ids"][0][i] if results["ids"] and results["ids"][0] else str(uuid.uuid4())
                    
                    entry = MemoryEntry(
                        id=entry_id,
                        content=doc,
                        metadata=metadata,
                        timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                        agent_id=metadata.get("agent_id"),
                        session_id=metadata.get("session_id")
                    )
                    entries.append(entry)
            
            logger.debug(f"Retrieved {len(entries)} memory entries for query: {query}")
            return entries
            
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
            results = self.collection.get(ids=[entry_id])
            
            if results["documents"] and results["documents"][0]:
                doc = results["documents"][0]
                metadata = results["metadatas"][0] if results["metadatas"] and results["metadatas"][0] else {}
                
                return MemoryEntry(
                    id=entry_id,
                    content=doc,
                    metadata=metadata,
                    timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                    agent_id=metadata.get("agent_id"),
                    session_id=metadata.get("session_id")
                )
            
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
            # Get existing entry
            existing = self.collection.get(ids=[entry_id])
            if not existing["documents"]:
                return False
            
            # Prepare updates
            update_data = {}
            if content is not None:
                update_data["documents"] = [content]
            if metadata is not None:
                existing_metadata = existing["metadatas"][0] if existing["metadatas"] else {}
                existing_metadata.update(metadata)
                existing_metadata["timestamp"] = datetime.now().isoformat()
                update_data["metadatas"] = [existing_metadata]
            
            # Update in ChromaDB
            self.collection.update(
                ids=[entry_id],
                **update_data
            )
            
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
            self.collection.delete(ids=[entry_id])
            logger.debug(f"Deleted memory entry: {entry_id}")
            return True
            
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
            # Build where clause for filtering
            where_clause = {}
            if agent_id:
                where_clause["agent_id"] = agent_id
            if session_id:
                where_clause["session_id"] = session_id
            
            if where_clause:
                # Get entries to delete
                results = self.collection.get(where=where_clause)
                if results["ids"]:
                    self.collection.delete(ids=results["ids"])
                    count = len(results["ids"])
                else:
                    count = 0
            else:
                # Clear entire collection
                self.collection.delete()
                count = self.collection.count()
            
            logger.info(f"Cleared {count} memory entries")
            return count
            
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
            results = self.collection.get(
                where={"session_id": session_id}
            )
            
            entries = []
            if results["documents"]:
                for i, doc in enumerate(results["documents"]):
                    metadata = results["metadatas"][i] if results["metadatas"] else {}
                    entry_id = results["ids"][i] if results["ids"] else str(uuid.uuid4())
                    
                    entry = MemoryEntry(
                        id=entry_id,
                        content=doc,
                        metadata=metadata,
                        timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                        agent_id=metadata.get("agent_id"),
                        session_id=metadata.get("session_id")
                    )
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
            results = self.collection.get(
                where={"agent_id": agent_id},
                limit=limit
            )
            
            entries = []
            if results["documents"]:
                for i, doc in enumerate(results["documents"]):
                    metadata = results["metadatas"][i] if results["metadatas"] else {}
                    entry_id = results["ids"][i] if results["ids"] else str(uuid.uuid4())
                    
                    entry = MemoryEntry(
                        id=entry_id,
                        content=doc,
                        metadata=metadata,
                        timestamp=datetime.fromisoformat(metadata.get("timestamp", datetime.now().isoformat())),
                        agent_id=metadata.get("agent_id"),
                        session_id=metadata.get("session_id")
                    )
                    entries.append(entry)
            
            # Sort by timestamp (most recent first)
            entries.sort(key=lambda x: x.timestamp, reverse=True)
            return entries
            
        except Exception as e:
            logger.error(f"Failed to get agent memories for {agent_id}: {e}")
            return []
