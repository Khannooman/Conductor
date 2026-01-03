"""
Quick test to verify core module types work correctly
"""

from agentic.core import (
    Agent,
    Node,
    NodeType,
    HITLConfig,
    HITLRequest,
    Tool,
    tool,
    FunctionalGuardrail,
    MCPServer,
    RuntimeConfig,
    Response
)


def test_node_creation():
    """Test Node creation and validation"""
    print("Testing Node creation...")
    
    def my_func(state):
        return state
    
    node = Node(
        name="test_node",
        func=my_func,
        node_type=NodeType.CUSTOM,
        description="Test node"
    )
    
    assert node.name == "test_node"
    assert node.node_type == NodeType.CUSTOM
    print("✓ Node creation works")


def test_hitl_config():
    """Test HITLConfig creation"""
    print("Testing HITLConfig...")
    
    hitl = HITLConfig(
        enabled=True,
        approval_required=["delete", "send_email"],
        timeout=300,
        fallback="error"
    )
    
    assert hitl.enabled == True
    assert hitl.requires_approval("delete") == True
    assert hitl.requires_approval("search") == False
    print("✓ HITLConfig works")


def test_tool_creation():
    """Test Tool creation"""
    print("Testing Tool...")
    
    @tool
    def search(query: str) -> str:
        """Search the web"""
        return f"Results for {query}"
    
    assert isinstance(search, Tool)
    assert search.name == "search"
    print("✓ Tool decorator works")


def test_guardrail_creation():
    """Test Guardrail creation"""
    print("Testing Guardrail...")
    
    def check_func(context, data):
        return True
    
    guard = FunctionalGuardrail(
        check_func=check_func,
        guardrail_name="test_guard"
    )
    
    assert guard.name == "test_guard"
    print("✓ Guardrail works")


def test_mcp_server():
    """Test MCPServer creation"""
    print("Testing MCPServer...")
    
    server = MCPServer.from_package(
        "@modelcontextprotocol/server-filesystem"
    )
    
    assert server.name == "filesystem"
    assert server.command == "npx"
    print("✓ MCPServer works")


def test_agent_with_proper_types():
    """Test Agent with all proper types"""
    print("Testing Agent with proper types...")
    
    # Create components
    @tool
    def search(query: str) -> str:
        return f"Results for {query}"
    
    validation_node = Node(
        name="validator",
        func=lambda state: state,
        node_type=NodeType.CUSTOM
    )
    
    hitl = HITLConfig(
        enabled=True,
        approval_required=["search"]
    )
    
    def check_func(context, data):
        return True
    
    guard = FunctionalGuardrail(
        check_func=check_func,
        guardrail_name="input_guard"
    )
    
    server = MCPServer.from_package("@modelcontextprotocol/server-filesystem")
    
    # Create agent with all types
    agent = Agent(
        name="test_agent",
        instructions="You are a test agent",
        tools=[search],  # List[Union[Tool, Callable]]
        custom_nodes=[validation_node],  # List[Node]
        hitl_config=hitl,  # HITLConfig
        input_guardrails=[guard],  # List[Guardrail]
        mcp_servers=[server]  # List[MCPServer]
    )
    
    assert agent.name == "test_agent"
    assert len(agent.tools) == 1
    assert len(agent.custom_nodes) == 1
    assert agent.hitl_config.enabled == True
    assert len(agent.input_guardrails) == 1
    assert len(agent.mcp_servers) == 1
    
    print("✓ Agent with proper types works")
    print(f"  Agent: {agent}")


def test_agent_fluent_api():
    """Test Agent fluent API"""
    print("Testing Agent fluent API...")
    
    @tool
    def search(query: str) -> str:
        return f"Results for {query}"
    
    agent = (
        Agent(
            name="fluent_agent",
            instructions="Test"
        )
        .add_tool(search)
        .add_custom_node(
            "validator",
            lambda state: state,
            NodeType.CUSTOM
        )
        .add_hitl(approval_required=["search"])
    )
    
    assert len(agent.tools) == 1
    assert len(agent.custom_nodes) == 1
    assert agent.hitl_config.enabled == True
    
    print("✓ Fluent API works")


def test_hitl_request():
    """Test HITLRequest"""
    print("Testing HITLRequest...")
    
    request = HITLRequest(
        request_id="req_123",
        agent_name="test_agent",
        tool_name="send_email",
        action_description="Send email to user"
    )
    
    assert request.is_pending() == True
    
    request.approve()
    assert request.approved == True
    assert request.is_pending() == False
    
    print("✓ HITLRequest works")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("CORE MODULE TYPE TESTS")
    print("="*60 + "\n")
    
    try:
        test_node_creation()
        test_hitl_config()
        test_tool_creation()
        test_guardrail_creation()
        test_mcp_server()
        test_agent_with_proper_types()
        test_agent_fluent_api()
        test_hitl_request()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60 + "\n")
        
        print("Core module is ready with proper types:")
        print("  ✓ Node and NodeType")
        print("  ✓ HITLConfig and HITLRequest")
        print("  ✓ Tool")
        print("  ✓ Guardrail")
        print("  ✓ MCPServer")
        print("  ✓ Agent using all proper types")
        print("  ✓ Fluent API")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
