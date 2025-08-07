"""Developer specialist agent for coding and software development tasks."""

import logging
from typing import Any, Dict, List, Optional

from .agent_base import AgentBase
from tools.file_tool import FileTool
from tools.shell_tool import ShellTool
from tools.web_search_tool import WebSearchTool
from memory.memory_base import MemoryBase
from tools.tool_base import ToolBase

logger = logging.getLogger(__name__)


class DeveloperAgent(AgentBase):
    """Agent specialized in software development, coding, and technical tasks."""
    
    def __init__(
        self,
        memory: Optional[MemoryBase] = None,
        tools: Optional[List[ToolBase]] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        agent_id: Optional[str] = None
    ):
        """Initialize the developer agent.
        
        Args:
            memory: Memory system for the agent
            tools: Additional tools (file, shell, and web tools are added by default)
            model_name: LLM model to use
            temperature: Temperature for model responses
            agent_id: Unique identifier for the agent
        """
        # Default tools for development
        default_tools = [
            FileTool(),
            ShellTool(),
            WebSearchTool()
        ]
        
        # Combine with provided tools
        all_tools = default_tools + (tools or [])
        
        super().__init__(
            name="Developer",
            role="Software Developer",
            goal="Design, implement, test, and maintain high-quality software solutions",
            backstory="""You are an experienced software developer with expertise in multiple programming 
            languages, frameworks, and development methodologies. You excel at writing clean, efficient, 
            and maintainable code, following best practices and industry standards. You have access to 
            file operations, shell commands, and web research capabilities to assist in development tasks.""",
            tools=all_tools,
            memory=memory,
            model_name=model_name,
            temperature=temperature,
            agent_id=agent_id
        )
    
    def _execute_goal_impl(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute development-specific goal implementation.
        
        Args:
            goal: Development goal to execute
            context: Additional context for the development task
            
        Returns:
            Development results
        """
        try:
            logger.info(f"Developer executing goal: {goal}")
            
            # If CrewAI is available, use it
            if self.crew_agent:
                return self._execute_with_crew(goal, context)
            else:
                # Fallback to manual development process
                return self._execute_manual_development(goal, context)
                
        except Exception as e:
            logger.error(f"Development execution failed: {e}")
            return {
                "success": False,
                "result": None,
                "error": str(e),
                "agent_id": self.agent_id,
                "goal": goal
            }
    
    def _execute_with_crew(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute development using CrewAI framework.
        
        Args:
            goal: Development goal
            context: Additional context
            
        Returns:
            Development results
        """
        try:
            from crewai import Task, Crew
            
            # Create development task
            task_description = f"""
            Development Goal: {goal}
            
            {'Context: ' + context if context else ''}
            
            Instructions:
            1. Analyze the requirements and break down the task
            2. Research best practices and technologies if needed
            3. Design the solution architecture
            4. Implement the code following best practices
            5. Test the implementation
            6. Document the solution
            7. Provide deployment or usage instructions
            
            Deliver:
            - Working code implementation
            - Documentation
            - Testing evidence
            - Usage instructions
            """
            
            task = Task(
                description=task_description,
                agent=self.crew_agent,
                expected_output="Complete software solution with code, documentation, and instructions"
            )
            
            # Create crew and execute
            crew = Crew(
                agents=[self.crew_agent],
                tasks=[task],
                verbose=True
            )
            
            result = crew.kickoff()
            
            return {
                "success": True,
                "result": str(result),
                "agent_id": self.agent_id,
                "goal": goal,
                "method": "crewai"
            }
            
        except Exception as e:
            logger.error(f"CrewAI execution failed: {e}")
            # Fallback to manual development
            return self._execute_manual_development(goal, context)
    
    def _execute_manual_development(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute development using manual process.
        
        Args:
            goal: Development goal
            context: Additional context
            
        Returns:
            Development results
        """
        development_log = []
        
        try:
            # Step 1: Recall relevant memories
            if self.memory:
                memories = self.recall(goal, limit=3)
                if memories:
                    development_log.append("## Previous Knowledge")
                    for memory in memories:
                        development_log.append(f"- {memory.content}")
                    development_log.append("")
            
            # Step 2: Research if needed (for new technologies or approaches)
            if any(keyword in goal.lower() for keyword in ["new", "learn", "research", "technology", "framework"]):
                web_tool = self.get_tool("web_search")
                if web_tool:
                    search_result = web_tool.run("search", query=f"{goal} best practices tutorial", num_results=3)
                    if search_result["success"]:
                        development_log.append("## Research Results")
                        for result in search_result["result"]:
                            development_log.append(f"- {result.get('title', 'No title')}: {result.get('url', '')}")
                        development_log.append("")
            
            # Step 3: Analyze current project structure
            file_tool = self.get_tool("file_tool")
            if file_tool:
                list_result = file_tool.run("list", path=".", recursive=False)
                if list_result["success"]:
                    development_log.append("## Current Project Structure")
                    for item in list_result["result"][:10]:  # Show first 10 items
                        development_log.append(f"- {item['name']} ({item['type']})")
                    development_log.append("")
            
            # Step 4: Development planning
            development_log.append("## Development Plan")
            development_log.append(f"**Goal:** {goal}")
            if context:
                development_log.append(f"**Context:** {context}")
            
            development_log.append("\n**Planned Steps:**")
            development_log.append("1. Analyze requirements")
            development_log.append("2. Design solution")
            development_log.append("3. Implement code")
            development_log.append("4. Test implementation")
            development_log.append("5. Document solution")
            development_log.append("")
            
            # Step 5: Basic implementation guidance
            development_log.append("## Implementation Guidance")
            
            # Provide technology-specific guidance based on goal
            if "python" in goal.lower():
                development_log.append("**Python Development Guidelines:**")
                development_log.append("- Follow PEP 8 style guidelines")
                development_log.append("- Use type hints")
                development_log.append("- Write docstrings for functions and classes")
                development_log.append("- Include error handling")
                development_log.append("- Add unit tests")
            elif "javascript" in goal.lower() or "js" in goal.lower():
                development_log.append("**JavaScript Development Guidelines:**")
                development_log.append("- Use modern ES6+ features")
                development_log.append("- Follow consistent naming conventions")
                development_log.append("- Include error handling")
                development_log.append("- Add JSDoc comments")
                development_log.append("- Use linting tools")
            elif "web" in goal.lower() or "html" in goal.lower():
                development_log.append("**Web Development Guidelines:**")
                development_log.append("- Use semantic HTML")
                development_log.append("- Implement responsive design")
                development_log.append("- Follow accessibility guidelines")
                development_log.append("- Optimize for performance")
                development_log.append("- Test across browsers")
            else:
                development_log.append("**General Development Guidelines:**")
                development_log.append("- Write clean, readable code")
                development_log.append("- Follow SOLID principles")
                development_log.append("- Include comprehensive tests")
                development_log.append("- Document code and APIs")
                development_log.append("- Use version control")
            
            development_log.append("")
            
            # Step 6: Create example structure or files if applicable
            if "create" in goal.lower() or "build" in goal.lower():
                development_log.append("## Next Steps")
                development_log.append("To proceed with implementation:")
                development_log.append("1. Create project directory structure")
                development_log.append("2. Set up development environment")
                development_log.append("3. Initialize version control")
                development_log.append("4. Implement core functionality")
                development_log.append("5. Add tests and documentation")
            
            # Step 7: Save development plan
            timestamp = self.created_at.strftime("%Y%m%d_%H%M%S")
            filename = f"development_plan_{timestamp}.md"
            content = "\n".join(development_log)
            
            if file_tool:
                save_result = file_tool.run("write", path=filename, content=content)
                if save_result["success"]:
                    development_log.append(f"\n**Development plan saved to:** {filename}")
            
            final_result = "\n".join(development_log)
            
            return {
                "success": True,
                "result": final_result,
                "agent_id": self.agent_id,
                "goal": goal,
                "method": "manual"
            }
            
        except Exception as e:
            logger.error(f"Manual development failed: {e}")
            return {
                "success": False,
                "result": None,
                "error": str(e),
                "agent_id": self.agent_id,
                "goal": goal
            }
    
    def code_review(self, file_path: str) -> Dict[str, Any]:
        """Perform a code review on a specific file.
        
        Args:
            file_path: Path to the file to review
            
        Returns:
            Code review results
        """
        goal = f"Perform a comprehensive code review of {file_path}, checking for best practices, potential issues, and improvements"
        context = "Focus on code quality, security, performance, and maintainability"
        
        return self.execute_goal(goal, context)
    
    def create_project(self, project_name: str, project_type: str, language: str = "python") -> Dict[str, Any]:
        """Create a new project with proper structure.
        
        Args:
            project_name: Name of the project
            project_type: Type of project (e.g., "web_app", "api", "cli_tool", "library")
            language: Programming language
            
        Returns:
            Project creation results
        """
        goal = f"Create a new {language} {project_type} project named '{project_name}' with proper directory structure, configuration files, and documentation"
        context = f"Project type: {project_type}, Language: {language}"
        
        return self.execute_goal(goal, context)
    
    def debug_issue(self, issue_description: str, file_path: Optional[str] = None) -> Dict[str, Any]:
        """Debug a specific issue in the code.
        
        Args:
            issue_description: Description of the issue
            file_path: Optional path to the problematic file
            
        Returns:
            Debug results
        """
        goal = f"Debug the following issue: {issue_description}"
        context = f"File: {file_path}" if file_path else "General debugging"
        
        return self.execute_goal(goal, context)
    
    def optimize_code(self, file_path: str, optimization_type: str = "performance") -> Dict[str, Any]:
        """Optimize code for specific criteria.
        
        Args:
            file_path: Path to the file to optimize
            optimization_type: Type of optimization ("performance", "memory", "readability", "security")
            
        Returns:
            Optimization results
        """
        goal = f"Optimize the code in {file_path} for {optimization_type}, providing specific improvements and explanations"
        context = f"Optimization focus: {optimization_type}"
        
        return self.execute_goal(goal, context)
    
    def write_tests(self, file_path: str, test_framework: str = "pytest") -> Dict[str, Any]:
        """Write tests for a specific file or module.
        
        Args:
            file_path: Path to the file to test
            test_framework: Testing framework to use
            
        Returns:
            Test writing results
        """
        goal = f"Write comprehensive tests for {file_path} using {test_framework}, covering various scenarios and edge cases"
        context = f"Test framework: {test_framework}"
        
        return self.execute_goal(goal, context)
