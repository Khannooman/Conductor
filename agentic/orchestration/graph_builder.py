"""
Constructs actual LangGraph structures
"""
from typing import List

from agentic.core import Agent

class GraphBuilder:
    """
    Builds LangGraph based on detected pattern
    """
    
    # Main orchestration graphs
    def build_supervisor_graph(self, agents: List[Agent]) -> CompiledGraph:
        """Supervisor pattern: one routes to many"""
        
    def build_peer_to_peer_graph(self, agents: List[Agent]) -> CompiledGraph:
        """Peer pattern: agents call each other"""
        
    def build_sequential_graph(self, agents: List[Agent]) -> CompiledGraph:
        """Sequential: A → B → C"""
        
    def build_custom_graph(self, agents: List[Agent]) -> CompiledGraph:
        """Custom: use agent.router and conditional_edges"""

        
class AgentSubgraphBuilder:
    """
    Builds subgraph for individual agent
    """
    
    def __init__(self, agent: Agent):
        self.agent = agent
        
    def build(self) -> CompiledGraph:
        """
        Build complete subgraph for this agent
        
        Structure:
        Input Mapper → [Custom Pre] → LLM → Tools → [Custom Post] → HITL → Output Mapper
        
        Returns compiled subgraph
        """
        
    def _create_llm_node(self) -> Callable:
        """Create LLM reasoning node"""
        
    def _create_tool_node(self) -> Callable:
        """Create tool execution node"""
        
    def _create_hitl_node(self) -> Callable:
        """Create HITL approval node"""
        
    def _create_input_mapper(self) -> Callable:
        """Map AgentState → AgentPrivateState"""
        
    def _create_output_mapper(self) -> Callable:
        """Map AgentPrivateState → AgentState"""
        
    def _wire_nodes(self):
        """Connect nodes based on execution_order or defaults"""