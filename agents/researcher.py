"""Research specialist agent for information gathering and analysis."""

import logging
from typing import Any, Dict, List, Optional

from .agent_base import AgentBase
from tools.web_search_tool import WebSearchTool
from tools.file_tool import FileTool
from memory.memory_base import MemoryBase
from tools.tool_base import ToolBase

logger = logging.getLogger(__name__)


class ResearcherAgent(AgentBase):
    """Agent specialized in research, information gathering, and analysis."""
    
    def __init__(
        self,
        memory: Optional[MemoryBase] = None,
        tools: Optional[List[ToolBase]] = None,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        agent_id: Optional[str] = None
    ):
        """Initialize the researcher agent.
        
        Args:
            memory: Memory system for the agent
            tools: Additional tools (web search and file tools are added by default)
            model_name: LLM model to use
            temperature: Temperature for model responses
            agent_id: Unique identifier for the agent
        """
        # Default tools for research
        default_tools = [
            WebSearchTool(),
            FileTool()
        ]
        
        # Combine with provided tools
        all_tools = default_tools + (tools or [])
        
        super().__init__(
            name="Researcher",
            role="Research Specialist",
            goal="Gather, analyze, and synthesize information from various sources to provide comprehensive insights and answers",
            backstory="""You are a skilled research specialist with expertise in information gathering, 
            analysis, and synthesis. You excel at finding relevant information from multiple sources, 
            evaluating credibility, and presenting findings in a clear and organized manner. 
            You have access to web search capabilities and can work with various file formats.""",
            tools=all_tools,
            memory=memory,
            model_name=model_name,
            temperature=temperature,
            agent_id=agent_id
        )
    
    def _execute_goal_impl(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute research-specific goal implementation.
        
        Args:
            goal: Research goal to execute
            context: Additional context for the research
            
        Returns:
            Research results
        """
        try:
            logger.info(f"Researcher executing goal: {goal}")
            
            # If CrewAI is available, use it
            if self.crew_agent:
                return self._execute_with_crew(goal, context)
            else:
                # Fallback to manual research process
                return self._execute_manual_research(goal, context)
                
        except Exception as e:
            logger.error(f"Research execution failed: {e}")
            return {
                "success": False,
                "result": None,
                "error": str(e),
                "agent_id": self.agent_id,
                "goal": goal
            }
    
    def _execute_with_crew(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute research using CrewAI framework.
        
        Args:
            goal: Research goal
            context: Additional context
            
        Returns:
            Research results
        """
        try:
            from crewai import Task, Crew
            
            # Create research task
            task_description = f"""
            Research Goal: {goal}
            
            {'Context: ' + context if context else ''}
            
            Instructions:
            1. Search for relevant information using web search
            2. Analyze and evaluate the credibility of sources
            3. Synthesize findings into a comprehensive report
            4. Provide clear conclusions and recommendations
            5. Save important findings to files if needed
            
            Deliver a well-structured research report with:
            - Executive summary
            - Key findings
            - Source analysis
            - Conclusions and recommendations
            """
            
            task = Task(
                description=task_description,
                agent=self.crew_agent,
                expected_output="A comprehensive research report with findings, analysis, and recommendations"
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
            # Fallback to manual research
            return self._execute_manual_research(goal, context)
    
    def _execute_manual_research(self, goal: str, context: Optional[str] = None) -> Dict[str, Any]:
        """Execute research using manual process.
        
        Args:
            goal: Research goal
            context: Additional context
            
        Returns:
            Research results
        """
        research_results = []
        
        try:
            # Step 1: Recall relevant memories
            if self.memory:
                memories = self.recall(goal, limit=5)
                if memories:
                    research_results.append("## Previous Knowledge")
                    for memory in memories:
                        research_results.append(f"- {memory.content}")
                    research_results.append("")
            
            # Step 2: Web search for information
            web_tool = self.get_tool("web_search")
            if web_tool:
                search_result = web_tool.run("search", query=goal, num_results=5)
                if search_result["success"]:
                    search_data = search_result["result"]
                    research_results.append("## Web Search Results")
                    
                    for i, result in enumerate(search_data, 1):
                        research_results.append(f"### {i}. {result.get('title', 'No title')}")
                        research_results.append(f"**URL:** {result.get('url', 'No URL')}")
                        research_results.append(f"**Summary:** {result.get('snippet', 'No summary')}")
                        research_results.append("")
                        
                        # Try to scrape content from top results
                        if i <= 3:  # Only scrape top 3 results
                            scrape_result = web_tool.run("scrape", url=result.get('url', ''))
                            if scrape_result["success"]:
                                content = scrape_result["result"]
                                text = content.get('text', '')[:1000]  # Limit text length
                                research_results.append(f"**Content Preview:** {text}...")
                                research_results.append("")
            
            # Step 3: Create synthesis
            research_results.append("## Research Summary")
            research_results.append(f"**Research Goal:** {goal}")
            if context:
                research_results.append(f"**Context:** {context}")
            
            research_results.append("\n**Key Findings:**")
            research_results.append("- Multiple sources have been analyzed")
            research_results.append("- Information has been gathered from web search")
            research_results.append("- Previous knowledge has been considered")
            
            # Step 4: Save results to file
            file_tool = self.get_tool("file_tool")
            if file_tool:
                timestamp = self.created_at.strftime("%Y%m%d_%H%M%S")
                filename = f"research_report_{timestamp}.md"
                content = "\n".join(research_results)
                
                save_result = file_tool.run("write", path=filename, content=content)
                if save_result["success"]:
                    research_results.append(f"\n**Report saved to:** {filename}")
            
            final_result = "\n".join(research_results)
            
            return {
                "success": True,
                "result": final_result,
                "agent_id": self.agent_id,
                "goal": goal,
                "method": "manual"
            }
            
        except Exception as e:
            logger.error(f"Manual research failed: {e}")
            return {
                "success": False,
                "result": None,
                "error": str(e),
                "agent_id": self.agent_id,
                "goal": goal
            }
    
    def research_topic(self, topic: str, depth: str = "basic") -> Dict[str, Any]:
        """Research a specific topic with varying depth.
        
        Args:
            topic: Topic to research
            depth: Research depth ("basic", "detailed", "comprehensive")
            
        Returns:
            Research results
        """
        context = f"Research depth: {depth}"
        
        if depth == "basic":
            goal = f"Provide a basic overview of {topic} including key concepts and main points"
        elif depth == "detailed":
            goal = f"Conduct detailed research on {topic} including analysis, examples, and implications"
        else:  # comprehensive
            goal = f"Perform comprehensive research on {topic} with in-depth analysis, multiple perspectives, and actionable insights"
        
        return self.execute_goal(goal, context)
    
    def fact_check(self, claim: str) -> Dict[str, Any]:
        """Fact-check a specific claim.
        
        Args:
            claim: Claim to fact-check
            
        Returns:
            Fact-checking results
        """
        goal = f"Fact-check the following claim and provide evidence: {claim}"
        context = "Focus on finding authoritative sources and verifying accuracy"
        
        return self.execute_goal(goal, context)
    
    def compare_topics(self, topic1: str, topic2: str) -> Dict[str, Any]:
        """Compare two topics or concepts.
        
        Args:
            topic1: First topic to compare
            topic2: Second topic to compare
            
        Returns:
            Comparison results
        """
        goal = f"Compare and contrast {topic1} and {topic2}, highlighting similarities, differences, and key insights"
        context = "Provide a balanced analysis with pros and cons for each"
        
        return self.execute_goal(goal, context)
    
    def trend_analysis(self, domain: str, timeframe: str = "current") -> Dict[str, Any]:
        """Analyze trends in a specific domain.
        
        Args:
            domain: Domain to analyze (e.g., "technology", "finance", "healthcare")
            timeframe: Timeframe for analysis ("current", "emerging", "historical")
            
        Returns:
            Trend analysis results
        """
        goal = f"Analyze {timeframe} trends in {domain}, identifying patterns, key developments, and future implications"
        context = f"Focus on {timeframe} timeframe and provide data-driven insights"
        
        return self.execute_goal(goal, context)
