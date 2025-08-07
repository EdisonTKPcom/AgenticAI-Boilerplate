"""
Example usage of the Agentic AI Boilerplate

This file demonstrates how to use the various components of the system.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from agents.researcher import ResearcherAgent
from agents.developer import DeveloperAgent
from memory.json_memory import JSONMemory
from tools.file_tool import FileTool
from tools.web_search_tool import WebSearchTool
from tools.shell_tool import ShellTool


def example_basic_usage():
    """Example of basic agent usage."""
    print("=== Basic Usage Example ===")
    
    # Create memory
    memory = JSONMemory("example")
    
    # Create researcher agent
    researcher = ResearcherAgent(memory=memory)
    
    # Execute a research goal
    result = researcher.research_topic("Python web frameworks", "basic")
    
    print(f"Research completed: {result['success']}")
    if result['success']:
        print("Result preview:")
        print(result['result'][:200] + "...")
    
    return result


def example_multi_agent_workflow():
    """Example of multi-agent workflow."""
    print("\n=== Multi-Agent Workflow Example ===")
    
    # Shared memory
    memory = JSONMemory("workflow")
    
    # Create agents
    researcher = ResearcherAgent(memory=memory)
    developer = DeveloperAgent(memory=memory)
    
    # Session for tracking related tasks
    session_id = "example_workflow"
    
    # Step 1: Research
    print("Step 1: Research phase...")
    researcher.start_session(session_id)
    research_result = researcher.research_topic("REST API best practices", "detailed")
    researcher.end_session()
    
    # Step 2: Development
    print("Step 2: Development phase...")
    developer.start_session(session_id)
    dev_result = developer.create_project("api_service", "api", "python")
    developer.end_session()
    
    # Show session history
    session_history = memory.get_session_history(session_id)
    print(f"\nSession history: {len(session_history)} entries")
    
    return research_result, dev_result


def example_custom_tools():
    """Example of using custom tools."""
    print("\n=== Custom Tools Example ===")
    
    # Create agent with specific tools
    file_tool = FileTool()
    web_tool = WebSearchTool()
    shell_tool = ShellTool()
    
    developer = DeveloperAgent(tools=[file_tool, shell_tool])
    
    # Use file tool directly
    print("Creating a sample file...")
    write_result = file_tool.run("write", 
                                path="example.py", 
                                content='print("Hello from Agentic AI!")')
    
    if write_result["success"]:
        print("File created successfully!")
        
        # Read it back
        read_result = file_tool.run("read", path="example.py")
        if read_result["success"]:
            print(f"File content: {read_result['result']}")
    
    return write_result


def example_memory_operations():
    """Example of memory operations."""
    print("\n=== Memory Operations Example ===")
    
    memory = JSONMemory("memory_demo")
    
    # Store some information
    memory_id1 = memory.store(
        "Python is a high-level programming language",
        metadata={"topic": "programming", "language": "python"}
    )
    
    memory_id2 = memory.store(
        "Machine learning is a subset of artificial intelligence",
        metadata={"topic": "ai", "category": "ml"}
    )
    
    # Search memories
    results = memory.retrieve("programming", limit=5)
    print(f"Found {len(results)} memories about programming:")
    for result in results:
        print(f"- {result.content}")
    
    # Update memory
    memory.update(memory_id1, 
                 content="Python is a versatile, high-level programming language",
                 metadata={"topic": "programming", "language": "python", "updated": True})
    
    # Get updated memory
    updated = memory.get_by_id(memory_id1)
    if updated:
        print(f"Updated memory: {updated.content}")
    
    return memory


def example_agent_specialization():
    """Example of agent specialization."""
    print("\n=== Agent Specialization Example ===")
    
    memory = JSONMemory("specialization")
    
    # Researcher specializes in information gathering
    researcher = ResearcherAgent(memory=memory)
    
    # Different research methods
    print("1. Basic research:")
    basic_research = researcher.research_topic("blockchain technology", "basic")
    
    print("2. Fact checking:")
    fact_check = researcher.fact_check("Bitcoin was created in 2009")
    
    print("3. Topic comparison:")
    comparison = researcher.compare_topics("Bitcoin", "Ethereum")
    
    # Developer specializes in code-related tasks
    developer = DeveloperAgent(memory=memory)
    
    print("4. Code review simulation:")
    code_review = developer.code_review("example.py")
    
    print("5. Project creation:")
    project = developer.create_project("blockchain_demo", "cli_tool", "python")
    
    results = [basic_research, fact_check, comparison, code_review, project]
    successful = sum(1 for r in results if r.get('success', False))
    
    print(f"\nCompleted {successful}/{len(results)} tasks successfully")
    
    return results


def main():
    """Run all examples."""
    print("🤖 Agentic AI Boilerplate Examples")
    print("=" * 50)
    
    try:
        # Run examples
        example_basic_usage()
        example_multi_agent_workflow()
        example_custom_tools()
        example_memory_operations()
        example_agent_specialization()
        
        print("\n✅ All examples completed!")
        print("\nNext steps:")
        print("1. Check the created files in your directory")
        print("2. Review the memory files in data/")
        print("3. Customize agents and tools for your use case")
        print("4. Run: python run.py --help for CLI usage")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        print("Make sure you have installed all dependencies:")
        print("pip install -r requirements.txt")


if __name__ == "__main__":
    main()
