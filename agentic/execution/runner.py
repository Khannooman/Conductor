"""
Runner module for executing agent workflows.
"""

from typing import Any, Dict, List, Optional, Union
import asyncio

from langgraph.graph.graph import CompiledGraph

from agentic.core.state import create_initial_state, AgentState
from agentic.core.config import RuntimeConfig
from agentic.orchestration.graph_builder import GraphBuilder
from agentic.core.agent import Agent

class AgentRunner:
    """
    Main entry point for running agentic workflows.
    """
    
    def __init__(self, config: Optional[RuntimeConfig] = None):
        self.config = config or RuntimeConfig()
        
    async def run(
        self,
        agents: Union[Agent, List[Agent]],
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        session_id: str = "default_session"
    ) -> Dict[str, Any]:
        """
        Run an agent workflow
        
        Args:
            agents: Single Agent or list of Agents
            prompt: Input prompt string
            context: Initial context variables
            session_id: Session identifier
            
        Returns:
            Final state dictionary
        """
        # 1. Normalize Agents
        if isinstance(agents, Agent):
            agents = [agents]
            
        # 2. Build Graph
        builder = GraphBuilder()
        for i, agent in enumerate(agents):
            builder.add_agent(agent, is_entry=(i==0))
        graph = builder.build()
        
        # 3. Prepare State
        initial_state = create_initial_state(
            session_id=session_id,
            context_variables=context or {}
        )
        
        # Add Input
        if isinstance(prompt, str):
            from langchain_core.messages import HumanMessage
            initial_state["messages"] = [HumanMessage(content=prompt)]
        # 4. Execute
        # Use ainvoke for async execution
        final_state = await graph.ainvoke(initial_state, config={"recursion_limit": self.config.max_turns})
        
        return final_state

# Convenience function
async def run(
    agents: Union[Agent, List[Agent]], 
    prompt: str,
    **kwargs
) -> Dict[str, Any]:
    """run the agent workflow"""
    runner = AgentRunner()
    return await runner.run(agents, prompt, **kwargs)