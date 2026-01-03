"""
Executes compiled graph
"""

class AgentExecutor:
    """
    Executes compiled LangGraph
    """
    
    def __init__(self, compiled_graph: CompiledGraph):
        self.graph = compiled_graph
        
    def execute(self, state: AgentState) -> Any:
        """
        Execute graph with state
        
        Handles:
        - Normal execution
        - HITL interrupts
        - Checkpointing
        - Streaming
        """
        
        # Execute graph
        result = self.graph.invoke(state)
        
        # Check for HITL interrupt
        if result.get("requires_human_approval"):
            result = self._handle_hitl(result)
        
        return result.get("final_output")
        
    def execute_streaming(self, state: AgentState):
        """Stream execution results"""
        for chunk in self.graph.stream(state):
            yield chunk
            
    def _handle_hitl(self, state: AgentState) -> AgentState:
        """
        Handle human-in-the-loop interrupt
        
        Pause execution, wait for approval, resume
        """