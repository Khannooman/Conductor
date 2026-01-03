"""
Example: Advanced Agent with Custom Nodes and HITL

This example demonstrates:
1. Custom execution nodes
2. Human-in-the-loop (HITL) for approval
3. Custom routing logic
4. Conditional execution flow
"""

from agentic.core import Agent, Node, HITLConfig, NodeType, tool
from agentic.llm.factory import create_llm


# ============ Define Custom Nodes ============

def validate_input_node(state: dict) -> dict:
    """Custom node to validate input before processing"""
    messages = state.get("messages", [])
    if not messages:
        raise ValueError("No messages to process")
    
    last_message = messages[-1]
    if len(last_message.get("content", "")) < 10:
        raise ValueError("Message too short - must be at least 10 characters")
    
    print("✓ Input validation passed")
    return state


def transform_output_node(state: dict) -> dict:
    """Custom node to transform output"""
    messages = state.get("messages", [])
    if messages:
        last_message = messages[-1]
        # Add a prefix to the output
        if "content" in last_message:
            last_message["content"] = f"[PROCESSED] {last_message['content']}"
    
    print("✓ Output transformed")
    return state


def logging_node(state: dict) -> dict:
    """Custom node for logging"""
    print(f"📝 Logging: {len(state.get('messages', []))} messages in state")
    print(f"📝 Context variables: {state.get('context_variables', {})}")
    return state


# ============ Define Tools ============

@tool
def search_web(query: str) -> str:
    """Search the web for information"""
    # Simulated search
    return f"Search results for: {query}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email (requires human approval)"""
    # This would actually send an email
    return f"Email sent to {to} with subject '{subject}'"


@tool
def delete_file(filepath: str) -> str:
    """Delete a file (requires human approval)"""
    # This would actually delete a file
    return f"File {filepath} deleted"


# ============ Custom Router ============

def custom_router(state: dict) -> str:
    """
    Custom routing logic based on state
    
    Returns the name of the next node to execute
    """
    messages = state.get("messages", [])
    
    if not messages:
        return "END"
    
    last_message = messages[-1]
    content = last_message.get("content", "").lower()
    
    # Route based on content
    if "error" in content:
        return "error_handler"
    elif "urgent" in content:
        return "priority_processor"
    else:
        return "END"


# ============ Example 1: Basic Agent with Custom Nodes ============

def example_1_custom_nodes():
    """Agent with custom validation and transformation nodes"""
    
    print("\n" + "="*60)
    print("Example 1: Agent with Custom Nodes")
    print("="*60 + "\n")
    
    # Create LLM
    llm = create_llm(provider="azure", model="gpt-4o")
    
    # Create custom nodes
    validation_node = Node(
        name="input_validator",
        func=validate_input_node,
        node_type=NodeType.CUSTOM,
        description="Validates input messages"
    )
    
    transform_node = Node(
        name="output_transformer",
        func=transform_output_node,
        node_type=NodeType.CUSTOM,
        description="Transforms output messages"
    )
    
    log_node = Node(
        name="logger",
        func=logging_node,
        node_type=NodeType.CUSTOM,
        description="Logs state information"
    )
    
    # Create agent with custom nodes
    agent = Agent(
        name="processor",
        instructions="You are a helpful assistant that processes user requests",
        llm=llm,
        custom_nodes=[validation_node, transform_node, log_node],
        execution_order=["input_validator", "llm", "output_transformer", "logger"],
        tools=[search_web]
    )
    
    print(f"Created agent: {agent}")
    print(f"Custom nodes: {[node.name for node in agent.custom_nodes]}")
    print(f"Execution order: {agent.execution_order}")


# ============ Example 2: Agent with HITL ============

def example_2_hitl():
    """Agent with human-in-the-loop for sensitive operations"""
    
    print("\n" + "="*60)
    print("Example 2: Agent with Human-in-the-Loop")
    print("="*60 + "\n")
    
    # Create LLM
    llm = create_llm(provider="azure", model="gpt-4o")
    
    # Define HITL notification callback
    def notify_human(message: str):
        print(f"🔔 NOTIFICATION: {message}")
    
    # Define custom HITL handler
    def custom_hitl_handler(state: dict) -> dict:
        """Custom handler for human approval"""
        print("\n" + "="*40)
        print("⏸️  HUMAN APPROVAL REQUIRED")
        print("="*40)
        
        messages = state.get("messages", [])
        if messages:
            last_message = messages[-1]
            print(f"Action: {last_message.get('content', 'N/A')}")
        
        # In a real implementation, this would wait for human input
        # For demo, we'll auto-approve
        approval = input("Approve? (y/n): ").lower()
        
        if approval == 'y':
            print("✅ Approved by human")
            state["human_approved"] = True
        else:
            print("❌ Rejected by human")
            state["human_approved"] = False
            
        return state
    
    # Create HITL configuration
    hitl_config = HITLConfig(
        enabled=True,
        approval_required=["send_email", "delete_file"],
        timeout=300,  # 5 minutes
        fallback="error",  # Error if timeout
        custom_handler=custom_hitl_handler,
        notification_callback=notify_human,
        prompt_message="Please review and approve this action"
    )
    
    # Create agent with HITL
    agent = Agent(
        name="email_assistant",
        instructions="You help users manage their emails and files",
        llm=llm,
        tools=[search_web, send_email, delete_file],
        hitl_config=hitl_config
    )
    
    print(f"Created agent: {agent}")
    print(f"HITL enabled: {agent.hitl_config.enabled}")
    print(f"Approval required for: {agent.hitl_config.approval_required}")
    
    # Test which tools require approval
    print(f"\nTool approval status:")
    for tool_func in agent.tools:
        tool_name = tool_func.name if hasattr(tool_func, 'name') else tool_func.__name__
        requires_approval = agent.requires_human_approval(tool_name)
        status = "🔒 Requires approval" if requires_approval else "✅ Auto-approved"
        print(f"  - {tool_name}: {status}")


# ============ Example 3: Agent with Custom Routing ============

def example_3_custom_routing():
    """Agent with custom routing logic"""
    
    print("\n" + "="*60)
    print("Example 3: Agent with Custom Routing")
    print("="*60 + "\n")
    
    # Create LLM
    llm = create_llm(provider="azure", model="gpt-4o")
    
    # Create error handler node
    error_handler_node = Node(
        name="error_handler",
        func=lambda state: {**state, "error_handled": True},
        node_type=NodeType.CUSTOM,
        description="Handles errors"
    )
    
    # Create priority processor node
    priority_node = Node(
        name="priority_processor",
        func=lambda state: {**state, "priority": "high"},
        node_type=NodeType.CUSTOM,
        description="Processes urgent requests"
    )
    
    # Create agent with custom router
    agent = Agent(
        name="smart_router",
        instructions="You are an assistant that routes requests intelligently",
        llm=llm,
        custom_nodes=[error_handler_node, priority_node],
        router=custom_router
    )
    
    print(f"Created agent: {agent}")
    print(f"Has custom router: {agent.router is not None}")
    print(f"Available routes: {[node.name for node in agent.custom_nodes]}")


# ============ Example 4: Fluent API (Method Chaining) ============

def example_4_fluent_api():
    """Using fluent API to build agent"""
    
    print("\n" + "="*60)
    print("Example 4: Fluent API (Method Chaining)")
    print("="*60 + "\n")
    
    # Create LLM
    llm = create_llm(provider="azure", model="gpt-4o")
    
    # Build agent using method chaining
    agent = (
        Agent(
            name="fluent_agent",
            instructions="You are a helpful assistant",
            llm=llm
        )
        .add_tool(search_web)
        .add_tool(send_email)
        .add_custom_node(
            name="validator",
            func=validate_input_node,
            node_type=NodeType.CUSTOM
        )
        .add_hitl(
            approval_required=["send_email"],
            timeout=300
        )
        .add_handoff(
            "specialist_agent",
            description="Hand off to specialist for complex queries"
        )
        .set_router(custom_router)
    )
    
    print(f"Created agent: {agent}")
    print(f"Configuration:")
    print(f"  - Tools: {len(agent.tools)}")
    print(f"  - Custom nodes: {len(agent.custom_nodes)}")
    print(f"  - HITL enabled: {agent.hitl_config.enabled if agent.hitl_config else False}")
    print(f"  - Handoffs: {len(agent.handoffs)}")
    print(f"  - Has router: {agent.router is not None}")


# ============ Example 5: Multi-Agent with Handoffs ============

def example_5_multi_agent():
    """Multiple agents with handoffs"""
    
    print("\n" + "="*60)
    print("Example 5: Multi-Agent System with Handoffs")
    print("="*60 + "\n")
    
    # Create LLM
    llm = create_llm(provider="azure", model="gpt-4o")
    
    # Create specialized agents
    researcher = Agent(
        name="researcher",
        instructions="You research topics and gather information",
        llm=llm,
        tools=[search_web]
    )
    
    writer = Agent(
        name="writer",
        instructions="You write content based on research",
        llm=llm,
        handoffs=["reviewer"]
    )
    
    reviewer = Agent(
        name="reviewer",
        instructions="You review and approve content",
        llm=llm,
        hitl_config=HITLConfig(
            enabled=True,
            always_review=True,
            prompt_message="Please review this content"
        )
    )
    
    # Create orchestrator that can hand off to specialists
    orchestrator = Agent(
        name="orchestrator",
        instructions="You coordinate between specialized agents",
        llm=llm,
        handoffs=[researcher, writer, reviewer],
        handoff_descriptions={
            "researcher": "Hand off when research is needed",
            "writer": "Hand off when content needs to be written",
            "reviewer": "Hand off when content needs review"
        }
    )
    
    print(f"Created orchestrator: {orchestrator}")
    print(f"Handoffs: {[h.name if hasattr(h, 'name') else h for h in orchestrator.handoffs]}")
    print(f"\nHandoff descriptions:")
    for agent_name, description in orchestrator.handoff_descriptions.items():
        print(f"  - {agent_name}: {description}")


# ============ Run Examples ============

if __name__ == "__main__":
    print("\n" + "="*60)
    print("ADVANCED AGENT EXAMPLES")
    print("Custom Nodes, HITL, and Routing")
    print("="*60)
    
    try:
        example_1_custom_nodes()
        example_2_hitl()
        example_3_custom_routing()
        example_4_fluent_api()
        example_5_multi_agent()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
