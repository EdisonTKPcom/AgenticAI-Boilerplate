"""Base tool interface for agent tools."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class ToolBase(ABC):
    """Abstract base class for all agent tools."""
    
    def __init__(self, name: str, description: str):
        """Initialize the tool.
        
        Args:
            name: Tool name
            description: Tool description for the agent
        """
        self.name = name
        self.description = description
    
    @abstractmethod
    def _run(self, *args, **kwargs) -> Any:
        """Execute the tool's main functionality.
        
        This method should be implemented by subclasses to define
        the specific behavior of the tool.
        
        Returns:
            Tool execution result
        """
        pass
    
    def run(self, *args, **kwargs) -> Dict[str, Any]:
        """Run the tool with error handling and logging.
        
        Returns:
            Dictionary containing success status, result, and error info
        """
        try:
            logger.info(f"Running tool: {self.name}")
            result = self._run(*args, **kwargs)
            
            return {
                "success": True,
                "result": result,
                "error": None,
                "tool_name": self.name
            }
            
        except Exception as e:
            error_msg = f"Tool {self.name} failed: {str(e)}"
            logger.error(error_msg)
            
            return {
                "success": False,
                "result": None,
                "error": error_msg,
                "tool_name": self.name
            }
    
    def get_schema(self) -> Dict[str, Any]:
        """Get the tool schema for agent integration.
        
        Returns:
            Tool schema dictionary
        """
        return {
            "name": self.name,
            "description": self.description,
            "function": self.run
        }
    
    def __str__(self) -> str:
        """String representation of the tool."""
        return f"Tool({self.name}): {self.description}"
    
    def __repr__(self) -> str:
        """Detailed string representation of the tool."""
        return f"<{self.__class__.__name__}(name='{self.name}')>"
