"""Base agent class for all AI agents."""

import uuid
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

try:
    from crewai import Agent, Task, Crew
    from langchain_openai import ChatOpenAI
except ImportError:
    Agent = Task = Crew = ChatOpenAI = None

from memory.memory_base import MemoryBase
from tools.tool_base import ToolBase
from config.settings import get_settings

logger = logging.getLogger(__name__)


class AgentBase(ABC):
    """Abstract base class for all AI agents."""
    
    def __init__(
        self,
        name: str,
        role: str,
        goal: str,
        backstory: str,
        tools: Optional[List[ToolBase]] = None,
        memory: Optional[MemoryBase] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        agent_id: Optional[str] = None
    ):
        """Initialize the agent.
        
        Args:
            name: Agent name
            role: Agent role description
            goal: Agent's primary goal
            backstory: Agent's background story
            tools: List of tools available to the agent
            memory: Memory system for the agent
            model_name: LLM model to use
            temperature: Temperature for model responses
            agent_id: Unique identifier for the agent
        """
        self.agent_id = agent_id or str(uuid.uuid4())
        self.name = name
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.tools = tools or []
        self.memory = memory
        self.settings = get_settings()
        
        # Model configuration
        self.model_name = model_name or self.settings.default_model
        self.temperature = temperature or self.settings.default_temperature
        
        # Session tracking
        self.current_session_id = None
        self.created_at = datetime.now()
        
        # Initialize LLM
        self.llm = self._create_llm()
        
        # Initialize CrewAI agent if available
        self.crew_agent = self._create_crew_agent()
        
        logger.info(f"Initialized agent: {self.name} ({self.agent_id})")
    
    def _create_llm(self) -> Optional[Any]:
        """Create the language model instance.
        
        Returns:
            LLM instance or None if not available
        """
        if ChatOpenAI is None:
            logger.warning("OpenAI not available, agent will have limited functionality")
            return None
        
        try:
            return ChatOpenAI(
                model=self.model_name,
                temperature=self.temperature,
                openai_api_key=self.settings.openai_api_key
            )
        except Exception as e:
            logger.error(f"Failed to create LLM: {e}")
            return None
    
    def _create_crew_agent(self) -> Optional[Any]:
        """Create CrewAI agent instance.
        
        Returns:
            CrewAI Agent instance or None if not available
        """
        if Agent is None or self.llm is None:
            return None
        
        try:
            # Convert tools to CrewAI format
            crew_tools = []
            for tool in self.tools:
                crew_tools.append(tool.run)
            
            return Agent(
                role=self.role,
                goal=self.goal,
                backstory=self.backstory,
                tools=crew_tools,
                llm=self.llm,
                verbose=True,
                allow_delegation=False,
                memory=True
            )
        except Exception as e:
            logger.error(f"Failed to create CrewAI agent: {e}")
            return None
    
    def start_session(self, session_id: Optional[str] = None) -> str:
        """Start a new session.
        
        Args:
            session_id: Optional session ID (generates one if not provided)
            
        Returns:
            Session ID
        """
        self.current_session_id = session_id or str(uuid.uuid4())
        
        # Store session start in memory
        if self.memory:
            self.memory.store(
                content=f"Session started: {self.name}",
                metadata={
                    "event_type": "session_start",
                    "agent_name": self.name,
                    "agent_role": self.role
                },
                agent_id=self.agent_id,
                session_id=self.current_session_id
            )
        
        logger.info(f"Started session {self.current_session_id} for agent {self.name}")
        return self.current_session_id
    
    def end_session(self) -> None:
        """End the current session."""
        if self.current_session_id and self.memory:
            self.memory.store(
                content=f"Session ended: {self.name}",
                metadata={
                    "event_type": "session_end",
                    "agent_name": self.name,
                    "agent_role": self.role
                },
                agent_id=self.agent_id,
                session_id=self.current_session_id
            )
        
        logger.info(f"Ended session {self.current_session_id} for agent {self.name}")
        self.current_session_id = None
    
    def add_tool(self, tool: ToolBase) -> None:
        """Add a tool to the agent.
        
        Args:
            tool: Tool to add
        """
        self.tools.append(tool)
        # Recreate CrewAI agent with new tools
        self.crew_agent = self._create_crew_agent()
        logger.info(f"Added tool {tool.name} to agent {self.name}")
    
    def remove_tool(self, tool_name: str) -> bool:
        """Remove a tool from the agent.
        
        Args:
            tool_name: Name of the tool to remove
            
        Returns:
            True if tool was removed, False otherwise
        """
        original_count = len(self.tools)
        self.tools = [tool for tool in self.tools if tool.name != tool_name]
        
        if len(self.tools) < original_count:
            # Recreate CrewAI agent with updated tools
            self.crew_agent = self._create_crew_agent()
            logger.info(f"Removed tool {tool_name} from agent {self.name}")
            return True
        
        return False
    
    def get_tool(self, tool_name: str) -> Optional[ToolBase]:
        """Get a tool by name.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Tool instance or None if not found
        """
        for tool in self.tools:
            if tool.name == tool_name:
                return tool
        return None
    
    def remember(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Optional[str]:
        """Store information in memory.
        
        Args:
            content: Content to remember
            metadata: Additional metadata
            
        Returns:
            Memory entry ID or None if no memory system
        """
        if not self.memory:
            return None
        
        return self.memory.store(
            content=content,
            metadata=metadata,
            agent_id=self.agent_id,
            session_id=self.current_session_id
        )
    
    def recall(self, query: str, limit: int = 5) -> List[Any]:
        """Retrieve relevant memories.
        
        Args:
            query: Search query
            limit: Maximum number of memories to retrieve
            
        Returns:
            List of relevant memories
        """
        if not self.memory:
            return []
        
        return self.memory.retrieve(
            query=query,
            limit=limit,
            agent_id=self.agent_id,
            session_id=self.current_session_id
        )
    
    def get_session_history(self) -> List[Any]:
        """Get the current session's memory history.
        
        Returns:
            List of session memories
        """
        if not self.memory or not self.current_session_id:
            return []
        
        return self.memory.get_session_history(self.current_session_id)
    
    def execute_goal(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute a specific goal.
        
        Args:
            goal: Goal to execute
            context: Additional context for the goal
            
        Returns:
            Execution result
        """
        # Start session if not already started
        if not self.current_session_id:
            self.start_session()
        
        # Remember the goal
        self.remember(
            content=f"Goal: {goal}",
            metadata={
                "event_type": "goal_assignment",
                "goal": goal,
                "context": context
            }
        )
        
        try:
            # Execute the goal using the specific agent implementation
            result = self._execute_goal_impl(goal, context)
            
            # Remember the result
            self.remember(
                content=f"Goal completed: {goal}\nResult: {result.get('result', 'No result')}",
                metadata={
                    "event_type": "goal_completion",
                    "goal": goal,
                    "success": result.get("success", False)
                }
            )
            
            return result
            
        except Exception as e:
            error_msg = f"Goal execution failed: {e}"
            logger.error(error_msg)
            
            # Remember the failure
            self.remember(
                content=f"Goal failed: {goal}\nError: {error_msg}",
                metadata={
                    "event_type": "goal_failure",
                    "goal": goal,
                    "error": error_msg
                }
            )
            
            return {
                "success": False,
                "result": None,
                "error": error_msg,
                "agent_id": self.agent_id,
                "goal": goal
            }
    
    @abstractmethod
    def _execute_goal_impl(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Implementation-specific goal execution.
        
        This method should be implemented by subclasses to define
        how the agent executes goals.
        
        Args:
            goal: Goal to execute
            context: Additional context
            
        Returns:
            Execution result dictionary
        """
        pass
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status information.
        
        Returns:
            Dictionary with agent status
        """
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "goal": self.goal,
            "model": self.model_name,
            "temperature": self.temperature,
            "tools_count": len(self.tools),
            "tools": [tool.name for tool in self.tools],
            "has_memory": self.memory is not None,
            "current_session": self.current_session_id,
            "created_at": self.created_at.isoformat(),
            "has_llm": self.llm is not None,
            "has_crew_agent": self.crew_agent is not None
        }
    
    def __str__(self) -> str:
        """String representation of the agent."""
        return f"Agent({self.name}): {self.role}"
    
    def __repr__(self) -> str:
        """Detailed string representation of the agent."""
        return f"<{self.__class__.__name__}(id='{self.agent_id}', name='{self.name}')>"
