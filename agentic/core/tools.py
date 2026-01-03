"""
Tool abstractions - wraps LangChain tools with addional features.
"""

from typing import Callable, Optional, Any, Dict
from dataclasses import dataclass
from langchain.tools import BaseTool, StructuredTool
from pydantic import BaseModel

from agentic.exceptions import ValidationError

@dataclass
class Tool:
    """
    Tool abstractions for agent actions

    Behind the scence: LangChain Tools with added features.

    Examples:
        From function:
        >>> @tool
        ... def search(query: str) -> str:
        ...     '''Search the web for information'''
        ...     return f"Results for {query}"
        
        From Tool class:
        >>> search_tool = Tool(
        ...     name="search",
        ...     description="Search the web",
        ...     func=lambda query: f"Results for {query}",
        ...     parameters={"query": {"type": "string"}}
        ... )
    """

    name: str
    description: str
    func: Callable
    parameters: Optional[Dict[str, Any]] = None
    return_direct: bool = False

    # Internal: cached LangChain tool
    _langchain_tool: Optional[BaseTool] = None

    def __post_init__(self):
        """Validate tool configuration"""
        if not self.name:
            raise ValidationError("Tool name cannot be empty")
        
        if not self.description:
            raise ValidationError(f"Tool '{self.name}' must have a description")
        
        if not callable(self.func):
            raise ValidationError(f"Tool '{self.name}' func must be callable")
        
    def to_langchain(self) -> BaseTool:
        """
        Convert to LangChain StructuredTool
        
        Returns:
            BaseTool: LangChain tool instance
        """
        if self._langchain_tool is None:
            self._langchain_tool = StructuredTool(
                name=self.name,
                description=self.description,
                func=self.func,
                return_direct=self.return_direct
            )
        
        return self._langchain_tool
    
    def __call__(self, *args, **kwargs) -> Any:
        """Make tool callable directly"""
        return self.func(*args, **kwargs)
    
    @staticmethod
    def from_langchain(langchain_tool: BaseTool) -> 'Tool':
        """
        Create Tool instance from existing LangChain tool

        Args:
            langchain_tool (BaseTool): LangChain BaseTool instance

        Returns:
            Tools: Wrapped Tools instance
        """
        tool = Tool(
            name=langchain_tool.name,
            description=langchain_tool.description,
            func=langchain_tool._run,
            return_direct=langchain_tool.return_direct
        )
        tool._langchain_tool = langchain_tool
        return tool
    
    @staticmethod
    def from_function(
        func: Callable,
        name: Optional[str] = None,
        description: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        return_direct: bool = False,
        **kwargs
    ) -> 'Tool':
        """
        Create Tool from a function
        
        Args:
            func: Function to wrap
            name: Tool name (defaults to function name)
            description: Tool description (defaults to docstring)
            return_direct: Whether to return output directly
            **kwargs: Additional parameters
        Returns:
            Tool: Wrapped tool
        """
        tool_name = name or func.__name__
        tool_description = description or func.__doc__ or f"Tool: {tool_name}"
        
        return Tool(
            name=tool_name,
            description=tool_description,
            func=func,
            parameters=parameters,
            return_direct=return_direct,
            **kwargs
        )
    
    def __repr__(self) -> str:
        return f"<Tool name={self.name} description={self.description}>"
    

def tool(
    func: Optional[Callable] = None,
    *,
    name: Optional[str] = None,
    description: Optional[str] = None,
    **kwargs
) -> Tool:
    """
    Decorator to create a Tool from a function
    
    Args:
        func: Function to decorate
        name: Optional custom name
        description: Optional custom description
        **kwargs: Additional tool configuration
        
    Returns:
        Tool: Wrapped tool
        
    Examples:
        >>> @tool
        ... def search(query: str) -> str:
        ...     '''Search the web'''
        ...     return f"Results for {query}"
        
        >>> @tool(name="web_search", description="Search the web")
        ... def my_search(q: str) -> str:
        ...     return f"Results for {q}"
    """
    def decorator(f: Callable) -> Tool:
        return Tool.from_function(f, name=name, description=description, **kwargs)
    
    return decorator(func) if func else decorator