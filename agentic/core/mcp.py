"""
MCP (Model Context Protocol) integration.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import subprocess
import json

from agentic.core.tools import Tool
from agentic.exceptions import AgentError

@dataclass
class MCPServer:
    """
    MCP Server configuration for agents

    Connect to Model Context Protocol (MCP) servers to access thier tools.

    Examples:
    Built-in MCP servers:
    >>> filesystem = MCPServer.from_package("@modelcontextprotocol/server-filesystem")
    >>> github = MCPServer.from_package("@modelcontextprotocol/server-github")
    
    Custom MCP server:
    >>> custom = MCPServer(
    ...     name="my_server",
    ...     command="node",
    ...     args=["path/to/server.js"],
    ...     env={"API_KEY": "..."}
    ... )
    """

    name: str
    command: str
    args: List[str]
    env: Dict[str, str] = field(default_factory=dict)

    # internal state
    _tools = Optional[List[Tool]] = field(default=None, init=False)
    _connected: bool = False

    def __post_init__(self):
        """Initialize MCP server"""
        if self.env is None:
            self.env = {}

    def connect(self):
        """
        connect to the MCP server and loads tool
        """
        if self._connected:
            return
        
        try:
            # Start MCP server process
            # Phase 1: Simple sync implementation
            # Phase 3: Full async implementation with MCP protocol
            self._tools = self._load_tools()
            self._connected = True

        except Exception as e:
            raise AgentError(f"Failed to connect to MCP server {self.name}: {e}")
        
    def _load_tools(self) -> List[Tool]:
        """
        Load tools from MCP server
        
        Phase 1: Stub implementation (returns empty list)
        Phase 3: Full MCP protocol implementation
        """
        # TODO Phase 3: Implement full MCP protocol
        # For Phase 1, we'll just return empty list
        # This allows the structure to be in place
        return []
    
    def get_tools(self) -> List[Tool]:
        """
        Get all tools from this MCP server
        
        Returns:
            List[Tool]: Available tools
        """
        if not self._connected:
            self.connect()
        
        return self._tools or []
    
    @staticmethod
    def from_package(package_name: str, **config) -> 'MCPServer':
        """
        Create MCP server from NPM package
        
        Args:
            package_name: NPM package name (e.g., "@modelcontextprotocol/server-filesystem")
            **config: Additional configuration (env vars, args)
            
        Returns:
            MCPServer: Configured MCP server
            
        Examples:
            >>> fs = MCPServer.from_package("@modelcontextprotocol/server-filesystem")
            >>> github = MCPServer.from_package(
            ...     "@modelcontextprotocol/server-github",
            ...     env={"GITHUB_TOKEN": "..."}
            ... )
        """
        # Parse package name to server name
        server_name = package_name.split('/')[-1].replace('server-', '')
        
        return MCPServer(
            name=server_name,
            command="npx",
            args=["-y", package_name],
            env=config.get("env", {})
        )
    
    def __repr__(self) -> str:
        return f"MCPServer(name='{self.name}', tools={len(self._tools or [])})"

