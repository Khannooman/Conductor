"""Custom exceptions for the framework"""


class AgenticError(Exception):
    """Base exception for all framework errors"""
    pass


class AgentError(AgenticError):
    """Error related to agent configuration or execution"""
    pass


class CompilationError(AgenticError):
    """Error during graph compilation"""
    pass


class ExecutionError(AgenticError):
    """Error during agent execution"""
    pass


class LLMError(AgenticError):
    """Error related to LLM providers"""
    pass


class ValidationError(AgenticError):
    """Error in input validation"""
    pass


class ConfigurationError(AgenticError):
    """Error in configuration"""
    pass


class GuardrailViolation(AgenticError):
    """Error raised when guardrail validation fails"""
    pass