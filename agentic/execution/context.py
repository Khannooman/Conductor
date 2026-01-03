"""
Manage execution context
"""

class ExecutionContext:
    """
    Manages execution context and state transformations
    """
    
    @staticmethod
    def map_to_private_state(
        agent_state: AgentState, 
        agent: Agent
    ) -> AgentPrivateState:
        """
        Extract relevant fields for agent subgraph
        
        AgentState → AgentPrivateState
        """
        
    @staticmethod
    def map_from_private_state(
        private_state: AgentPrivateState,
        agent_state: AgentState,
        agent: Agent
    ) -> AgentState:
        """
        Merge private state back to shared state
        
        AgentPrivateState → AgentState
        
        Updates:
        - messages
        - context_variables
        - agent_outputs
        - next_agent (if handoff)
        - turn_count
        """