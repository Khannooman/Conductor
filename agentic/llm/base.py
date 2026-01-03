import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, TypeVar, Generic, Type, Union, AsyncIterator
from threading import Lock
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

TConfig = TypeVar('TConfig')


class LLMException(Exception):
    """Base exception for LLM operations."""
    pass


class ConfigurationException(LLMException):
    """Raised when LLM configuration fails."""
    pass


class InvocationException(LLMException):
    """Raised when LLM invocation fails."""
    pass


class LLMResponseFormat(Enum):
    """Response format types."""
    TEXT = "text"
    STRUCTURED = "structured"
    JSON = "json"
    STREAM = "stream"


@dataclass
class LLMUsageStats:
    """Container for LLM usage statistics."""
    total_tokens: int
    prompt_tokens: int
    completion_tokens: int
    total_cost: float


@dataclass
class LLMResponse:
    """Container for LLM response with metadata."""
    content: Any
    usage_stats: Optional[LLMUsageStats]
    response_format: LLMResponseFormat
    model_name: str


class BaseLLMManager(ABC, Generic[TConfig]):
    """
    Abstract base class for all LLM managers.
    
    Provides:
    - Singleton pattern
    - Configuration management
    - Common LLM interface (text, structured, streaming)
    - Usage tracking
    - Resource cleanup
    - Error handling
    
    Usage:
        class MyLLMManager(BaseLLMManager[MyConfig]):
            def _create_llm_model(self):
                # Implement model initialization
                pass
            
            async def invoke_text(self, prompt: str):
                # Implement text invocation
                pass
    """
    
    _instance: Optional['BaseLLMManager'] = None
    _lock: Lock = Lock()
    
    def __new__(cls, *args, **kwargs):
        """
        Singleton pattern implementation.
        
        Ensures only one instance of each LLM manager exists.
        """
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, config: Optional[TConfig] = None):
        """
        Initialize LLM manager.
        
        Args:
            config: LLM configuration object
        """
        if self._initialized:
            return
        
        self.config: Optional[TConfig] = config
        self._llm_model = None
        self._is_initialized = False
        self._initialized = True
        
        logger.info(f"{self.__class__.__name__} initialized")
    
    @abstractmethod
    def _create_llm_model(self) -> Any:
        """
        Create and configure LLM model.
        
        Must be implemented by subclass.
        
        Returns:
            LLM model instance
        """
        pass
    
    @abstractmethod
    async def invoke_text(self, prompt: str, **kwargs) -> LLMResponse:
        """
        Generate text response from prompt.
        
        Must be implemented by subclass.
        
        Args:
            prompt: Input prompt
            **kwargs: Additional model-specific parameters
            
        Returns:
            LLMResponse with text content
        """
        pass
    
    @abstractmethod
    async def invoke_structured(
        self,
        prompt: str,
        schema: Type[Any],
        **kwargs
    ) -> LLMResponse:
        """
        Generate structured response using a schema.
        
        Must be implemented by subclass.
        
        Args:
            prompt: Input prompt
            schema: Output schema (Pydantic model, JSON schema, etc.)
            **kwargs: Additional model-specific parameters
            
        Returns:
            LLMResponse with structured content
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on LLM service.
        
        Must be implemented by subclass.
        
        Returns:
            Health status information
        """
        pass
    
    def get_llm_model(self) -> Any:
        """
        Get or create LLM model (lazy loading).
        
        Returns:
            LLM model instance
        """
        if not self._llm_model or not self._is_initialized:
            self._llm_model = self._create_llm_model()
            self._is_initialized = True
            logger.info(f"{self.__class__.__name__} LLM model created")
        
        return self._llm_model
    
    async def invoke_with_messages(
        self,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> LLMResponse:
        """
        Invoke LLM with a list of messages (chat format).
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            **kwargs: Additional parameters
            
        Returns:
            LLMResponse with content
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement invoke_with_messages()"
        )
    
    async def stream_text(
        self,
        prompt: str,
        **kwargs
    ) -> AsyncIterator[str]:
        """
        Stream text response token by token.
        
        Args:
            prompt: Input prompt
            **kwargs: Additional parameters
            
        Yields:
            Text chunks as they are generated
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement stream_text()"
        )
    
    def validate_prompt(self, prompt: str) -> None:
        """
        Validate input prompt.
        
        Args:
            prompt: Prompt to validate
            
        Raises:
            ValueError: If prompt is invalid
        """
        if not prompt:
            raise ValueError("Prompt cannot be empty")
        
        if not isinstance(prompt, str):
            raise ValueError(f"Prompt must be string, got {type(prompt)}")
        
        if len(prompt.strip()) < 1:
            raise ValueError("Prompt must contain at least one character")
    
    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int
    ) -> float:
        """
        Calculate estimated cost based on token usage.
        
        Override in subclass with specific pricing.
        
        Args:
            prompt_tokens: Number of input tokens
            completion_tokens: Number of output tokens
            
        Returns:
            Estimated cost in USD
        """
        return 0.0
    
    @property
    def is_initialized(self) -> bool:
        """Check if LLM model is initialized."""
        return self._is_initialized
    
    @property
    def model_name(self) -> str:
        """
        Get model name from configuration.
        
        Returns:
            Model name or 'unknown'
        """
        if hasattr(self.config, 'model'):
            return self.config.model
        if hasattr(self.config, 'azure_chat_model'):
            return self.config.azure_chat_model
        if hasattr(self.config, 'model_name'):
            return self.config.model_name
        return 'unknown'
    
    @property
    def temperature(self) -> float:
        """
        Get temperature from configuration.
        
        Returns:
            Temperature value or default 0.7
        """
        if hasattr(self.config, 'temperature'):
            return self.config.temperature
        return 0.7
    
    def get_info(self) -> Dict[str, Any]:
        """
        Get LLM manager information.
        
        Returns:
            Dictionary with manager info
        """
        return {
            "manager": self.__class__.__name__,
            "model": self.model_name,
            "temperature": self.temperature,
            "initialized": self._is_initialized
        }
    
    async def cleanup(self) -> None:
        """
        Cleanup resources.
        
        Called during application shutdown.
        Override in subclass if needed.
        """
        try:
            self._llm_model = None
            self._is_initialized = False
            logger.info(f"{self.__class__.__name__} cleanup completed")
        except Exception as e:
            logger.error(f"{self.__class__.__name__} cleanup failed: {e}")
    
    def __repr__(self) -> str:
        """String representation."""
        return (
            f"{self.__class__.__name__}("
            f"model={self.model_name}, "
            f"temperature={self.temperature}, "
            f"initialized={self._is_initialized})"
        )
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.get_llm_model()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.cleanup()


class OpenAIBaseLLM(BaseLLMManager[TConfig]):
    """
    Base class specific to OpenAI-compatible LLM providers.
    
    Provides common functionality for OpenAI, Azure OpenAI, and
    other OpenAI-compatible LLM services.
    """
    
    async def invoke_with_template(
        self,
        template: Any,
        input_values: Dict[str, Any],
        output_parser: Optional[Any] = None
    ) -> LLMResponse:
        """
        Invoke using LangChain templates and optional output parser.
        
        Args:
            template: Prompt template
            input_values: Values for template variables
            output_parser: Optional structured output parser
            
        Returns:
            LLMResponse with parsed or raw content
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement invoke_with_template()"
        )
    
    async def invoke_with_image(
        self,
        prompt: str,
        image_data: Union[str, bytes],
        schema: Optional[Type[Any]] = None,
        **kwargs
    ) -> LLMResponse:
        """
        Invoke with image input and optional structured output.
        
        Args:
            prompt: Text prompt to accompany the image
            image_data: base64-encoded image string or bytes
            schema: Optional schema for structured output
            **kwargs: Additional parameters
            
        Returns:
            LLMResponse with structured or text content
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement invoke_with_image()"
        )
    
    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int
    ) -> float:
        """
        Calculate cost for OpenAI models.
        
        Override with specific pricing for your models.
        
        Args:
            prompt_tokens: Number of input tokens
            completion_tokens: Number of output tokens
            
        Returns:
            Estimated cost in USD
        """
        pricing = {
            "gpt-4": {"input": 0.03 / 1000, "output": 0.06 / 1000},
            "gpt-4-turbo": {"input": 0.01 / 1000, "output": 0.03 / 1000},
            "gpt-4o": {"input": 0.005 / 1000, "output": 0.015 / 1000},
            "gpt-4o-mini": {"input": 0.00015 / 1000, "output": 0.0006 / 1000},
            "gpt-3.5-turbo": {"input": 0.0005 / 1000, "output": 0.0015 / 1000},
        }
        
        model_name = self.model_name.lower()
        
        for model, price in pricing.items():
            if model in model_name:
                input_cost = prompt_tokens * price["input"]
                output_cost = completion_tokens * price["output"]
                return input_cost + output_cost
        
        return 0.0
    
    async def count_tokens(self, text: str) -> int:
        """
        Count tokens in text (approximate for OpenAI models).
        
        Args:
            text: Input text
            
        Returns:
            Approximate token count
        """
        return len(text) // 4


class AnthropicBaseLLM(BaseLLMManager[TConfig]):
    """
    Base class specific to Anthropic Claude models.
    
    Provides common functionality for Claude API.
    """
    
    def calculate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int
    ) -> float:
        """
        Calculate cost for Anthropic Claude models.
        
        Args:
            prompt_tokens: Number of input tokens
            completion_tokens: Number of output tokens
            
        Returns:
            Estimated cost in USD
        """
        pricing = {
            "claude-3-opus": {"input": 0.015 / 1000, "output": 0.075 / 1000},
            "claude-3-sonnet": {"input": 0.003 / 1000, "output": 0.015 / 1000},
            "claude-3-haiku": {"input": 0.00025 / 1000, "output": 0.00125 / 1000},
        }
        
        model_name = self.model_name.lower()
        
        for model, price in pricing.items():
            if model in model_name:
                input_cost = prompt_tokens * price["input"]
                output_cost = completion_tokens * price["output"]
                return input_cost + output_cost
        
        return 0.0


class HuggingFaceBaseLLM(BaseLLMManager[TConfig]):
    """
    Base class specific to HuggingFace models.
    
    Provides common functionality for HuggingFace transformers.
    """
    
    @abstractmethod
    def get_tokenizer(self) -> Any:
        """
        Get HuggingFace tokenizer.
        
        Returns:
            Tokenizer instance
        """
        pass
    
    async def count_tokens(self, text: str) -> int:
        """
        Count tokens using HuggingFace tokenizer.
        
        Args:
            text: Input text
            
        Returns:
            Exact token count
        """
        tokenizer = self.get_tokenizer()
        return len(tokenizer.encode(text))

