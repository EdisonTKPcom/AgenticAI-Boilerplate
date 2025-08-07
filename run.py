"""
Agentic AI Boilerplate - Main Entry Point

A modular and extensible framework for building multi-agent AI systems.
"""

import logging
import sys
import uuid
from pathlib import Path
from typing import Optional, Dict, Any, List
import argparse

try:
    import typer
    from rich.console import Console
    from rich.logging import RichHandler
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    typer = None
    Console = None

# Setup path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import get_settings
from agents.researcher import ResearcherAgent
from agents.developer import DeveloperAgent
from memory.vector_memory import VectorMemory
from memory.json_memory import JSONMemory

# Configure logging
def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration."""
    settings = get_settings()
    
    log_level = logging.DEBUG if verbose else getattr(logging, settings.log_level.upper())
    
    # Create logs directory
    settings.logs_dir.mkdir(exist_ok=True)
    
    # Configure handlers
    handlers = []
    
    if RICH_AVAILABLE:
        # Rich console handler
        console_handler = RichHandler(
            console=Console(),
            show_time=True,
            show_path=False
        )
        console_handler.setLevel(log_level)
        handlers.append(console_handler)
    else:
        # Standard console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        handlers.append(console_handler)
    
    # File handler
    file_handler = logging.FileHandler(settings.log_file)
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    handlers.append(file_handler)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        handlers=handlers,
        force=True
    )

logger = logging.getLogger(__name__)


class AgenticAI:
    """Main class for the Agentic AI system."""
    
    def __init__(self, memory_type: str = "json", verbose: bool = False):
        """Initialize the Agentic AI system.
        
        Args:
            memory_type: Type of memory to use ("vector" or "json")
            verbose: Enable verbose logging
        """
        setup_logging(verbose)
        self.settings = get_settings()
        self.console = Console() if RICH_AVAILABLE else None
        
        # Initialize memory
        self.memory = self._create_memory(memory_type)
        
        # Initialize agents
        self.agents = {
            "researcher": ResearcherAgent(memory=self.memory),
            "developer": DeveloperAgent(memory=self.memory)
        }
        
        logger.info(f"Initialized Agentic AI with {memory_type} memory")
        
        if self.console:
            self.console.print(
                Panel(
                    f"[bold green]Agentic AI Initialized[/bold green]\n"
                    f"Memory Type: {memory_type}\n"
                    f"Available Agents: {', '.join(self.agents.keys())}",
                    title="🤖 Agentic AI Boilerplate",
                    border_style="green"
                )
            )
    
    def _create_memory(self, memory_type: str):
        """Create memory instance based on type.
        
        Args:
            memory_type: Type of memory ("vector" or "json")
            
        Returns:
            Memory instance
        """
        try:
            if memory_type.lower() == "vector":
                return VectorMemory()
            else:
                return JSONMemory()
        except Exception as e:
            logger.warning(f"Failed to create {memory_type} memory, falling back to JSON: {e}")
            return JSONMemory()
    
    def run_goal(
        self,
        goal: str,
        agent_type: str = "researcher",
        context: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Run a goal using the specified agent.
        
        Args:
            goal: Goal to execute
            agent_type: Type of agent to use
            context: Additional context
            session_id: Session ID for tracking
            
        Returns:
            Execution results
        """
        if agent_type not in self.agents:
            raise ValueError(f"Unknown agent type: {agent_type}. Available: {list(self.agents.keys())}")
        
        agent = self.agents[agent_type]
        
        # Start session
        if not session_id:
            session_id = str(uuid.uuid4())
        
        agent.start_session(session_id)
        
        try:
            if self.console:
                self.console.print(f"\n[bold blue]🎯 Executing Goal:[/bold blue] {goal}")
                self.console.print(f"[dim]Agent: {agent_type} | Session: {session_id}[/dim]\n")
            
            # Execute goal
            result = agent.execute_goal(goal, context)
            
            if self.console:
                if result["success"]:
                    self.console.print(f"[bold green]✅ Goal Completed Successfully[/bold green]\n")
                    self.console.print(Panel(
                        result.get("result", "No result"),
                        title="📋 Results",
                        border_style="green"
                    ))
                else:
                    self.console.print(f"[bold red]❌ Goal Failed[/bold red]")
                    self.console.print(f"[red]Error: {result.get('error', 'Unknown error')}[/red]")
            
            return result
            
        finally:
            agent.end_session()
    
    def list_agents(self) -> None:
        """List all available agents and their status."""
        if self.console:
            table = Table(title="🤖 Available Agents")
            table.add_column("Name", style="cyan")
            table.add_column("Role", style="green")
            table.add_column("Tools", style="yellow")
            table.add_column("Memory", style="magenta")
            
            for name, agent in self.agents.items():
                status = agent.get_status()
                table.add_row(
                    status["name"],
                    status["role"],
                    str(status["tools_count"]),
                    "✅" if status["has_memory"] else "❌"
                )
            
            self.console.print(table)
        else:
            print("\n=== Available Agents ===")
            for name, agent in self.agents.items():
                status = agent.get_status()
                print(f"- {status['name']}: {status['role']}")
                print(f"  Tools: {status['tools_count']} | Memory: {'Yes' if status['has_memory'] else 'No'}")
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory usage statistics.
        
        Returns:
            Memory statistics
        """
        stats = {
            "memory_type": type(self.memory).__name__,
            "collection_name": getattr(self.memory, 'collection_name', 'default')
        }
        
        # Try to get more specific stats based on memory type
        try:
            if hasattr(self.memory, 'collection'):
                # Vector memory stats
                stats["total_entries"] = self.memory.collection.count()
            elif hasattr(self.memory, '_load_data'):
                # JSON memory stats
                data = self.memory._load_data()
                stats["total_entries"] = len(data)
        except Exception as e:
            logger.warning(f"Could not get memory stats: {e}")
            stats["total_entries"] = "Unknown"
        
        return stats


def create_app():
    """Create the Typer app if available, otherwise return None."""
    if not RICH_AVAILABLE or not typer:
        return None
    
    app = typer.Typer(
        name="agentic-ai",
        help="Agentic AI Boilerplate - Multi-agent AI system",
        add_completion=False
    )
    
    @app.command()
    def run(
        goal: str = typer.Argument(..., help="Goal to execute"),
        agent_type: str = typer.Option("researcher", "--agent", "-a", help="Agent type (researcher/developer)"),
        memory_type: str = typer.Option("json", "--memory", "-m", help="Memory type (vector/json)"),
        context: Optional[str] = typer.Option(None, "--context", "-c", help="Additional context"),
        verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output"),
        session_id: Optional[str] = typer.Option(None, "--session", "-s", help="Session ID")
    ):
        """Run a goal using the Agentic AI system."""
        ai = AgenticAI(memory_type=memory_type, verbose=verbose)
        result = ai.run_goal(goal, agent_type, context, session_id)
        
        if not result["success"]:
            raise typer.Exit(1)
    
    @app.command()
    def list_agents(
        memory_type: str = typer.Option("json", "--memory", "-m", help="Memory type"),
        verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
    ):
        """List all available agents."""
        ai = AgenticAI(memory_type=memory_type, verbose=verbose)
        ai.list_agents()
    
    @app.command()
    def memory_stats(
        memory_type: str = typer.Option("json", "--memory", "-m", help="Memory type"),
        verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
    ):
        """Show memory usage statistics."""
        ai = AgenticAI(memory_type=memory_type, verbose=verbose)
        stats = ai.get_memory_stats()
        
        console = Console()
        table = Table(title="📊 Memory Statistics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        for key, value in stats.items():
            table.add_row(key.replace("_", " ").title(), str(value))
        
        console.print(table)
    
    return app


def main():
    """Main entry point."""
    # Try to use Typer if available
    app = create_app()
    
    if app:
        app()
    else:
        # Fallback to argparse
        parser = argparse.ArgumentParser(description="Agentic AI Boilerplate")
        parser.add_argument("goal", help="Goal to execute")
        parser.add_argument("--agent", "-a", default="researcher", choices=["researcher", "developer"],
                          help="Agent type")
        parser.add_argument("--memory", "-m", default="json", choices=["vector", "json"],
                          help="Memory type")
        parser.add_argument("--context", "-c", help="Additional context")
        parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")
        parser.add_argument("--session", "-s", help="Session ID")
        
        args = parser.parse_args()
        
        ai = AgenticAI(memory_type=args.memory, verbose=args.verbose)
        result = ai.run_goal(args.goal, args.agent, args.context, args.session)
        
        if not result["success"]:
            print(f"Error: {result.get('error', 'Unknown error')}")
            sys.exit(1)
        else:
            print("\nResult:")
            print(result.get("result", "No result"))


if __name__ == "__main__":
    main()
