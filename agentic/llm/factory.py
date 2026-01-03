import logging
import threading
import traceback
from dataclasses import dataclass
from typing import Dict, Union, Optional, Type, Any, List
from contextlib import contextmanager

from pydantic import BaseModel
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_core.runnables import RunnableSequence

from shared.enums.env_keys import EnvKeys
from shared.utils.utility_manager import UtilityManager
from shared.llm.base_llm_manager import (
    OpenAIBaseLLM,
    LLMException,
    LLMResponse,
    LLMUsageStats,
    LLMResponseFormat
)

logger = logging.getLogger(__name__)


class OpenAILLMException(LLMException):
    """Custom exception for OpenAI LLM operations."""
    pass

@dataclass(frozen=True)
class OpenAILLMConfig:
    """OpenAI LLM Configuration class"""
    azure_endpoint: str
    azure_api_key: str
    azure_chat_model: str
    azure_openai_api_version: str
    temperature: float
    verbose: bool

    def __post_init__(self) -> None:
        """Validate configuration after initialization."""
        self._validate_config()

    def _validate_config(self) -> None:
        """Validate configuration after initialization."""
        
        if not self.azure_endpoint:
            raise ValueError("Axure OpenAI End point is required")
        
        if not self.azure_api_key:
            raise ValueError("OpenAI API key is required")
        
        if not self.azure_chat_model:
            raise ValueError("OpenAI model is required")
        
        if not (0.0 <= self.temperature <= 1.0):
            raise ValueError("Temperature must be between 0.0 and 1.0")
        
    def __repr__(self) -> str:
        """String representation hiding sensitive information."""
        return (f"OpenAILLMConfig(api_key=*****, model={self.azure_chat_model}, "
                f"temperature={self.temperature}, verbose={self.verbose})")
    


class OpenAILLMManager(OpenAIBaseLLM[OpenAILLMConfig], UtilityManager):
    """
    Azure OpenAI LLM Manager.
    
    Manages Azure OpenAI chat operations with retry logic.
    Inherits from OpenAIBaseLLM for common patterns.
    """
    
    _instance: Optional['OpenAILLMManager'] = None
    _MAX_RETRIES = 5

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        verbose: Optional[bool] = False,
        azure_openai_base_url: Optional[str] = None,
        azure_openai_api_version: Optional[str] = None
    ) -> None:
        """
        Initialize Azure OpenAI LLM manager.

        Args:
            api_key: Azure OpenAI API key
            model: LLM model name
            temperature: Temperature for generation
            verbose: Verbosity flag
            azure_openai_base_url: Azure endpoint URL
            azure_openai_api_version: API version
        """
        # Initialize UtilityManager for env access
        if not hasattr(self, '_utility_initialized'):
            UtilityManager.__init__(self)
            self._utility_initialized = True
        
        # Initialize config
        config = self._initialize_credentials(
            api_key=api_key,
            model=model,
            temperature=temperature,
            verbose=verbose,
            azure_openai_base_url=azure_openai_base_url,
            azure_openai_api_version=azure_openai_api_version
        )
        
        # Initialize base LLM manager
        OpenAIBaseLLM.__init__(self, config=config)
        
        # Setup LLM model immediately
        self._setup_llm()
        
        logger.info(
            f"OpenAI LLM Manager initialized with model: "
            f"{self.config.azure_chat_model}"
        )


    def _initialize_credentials(
        self,
        api_key: Optional[str],
        model: Optional[str],
        temperature: Optional[float],
        verbose: Optional[bool],
        azure_openai_base_url: Optional[str],
        azure_openai_api_version: Optional[str]
    ) -> OpenAILLMConfig:
        """
        Set up LLM configuration from parameters or environment variables.

        Args:
            api_key: Optional OpenAI API key.
            model: Optional LLM model name.
            temperature: Optional temperature for LLM generation.
            verbose: Optional verbosity flag.
            azure_openai_base_url: Azure OpenAI base url
            azure_openai_api_version: Azure openai base version

        Returns:
            OpenAILLMConfig: Configuration object with LLM settings.

        Raises:
            OpenAILLMException: If configuration initialization fails.
        """
        try:
            config = OpenAILLMConfig(
                azure_api_key=api_key or self.get_env_variable(EnvKeys.AZURE_OPENAI_KEY.value),
                azure_chat_model=model or self.get_env_variable(EnvKeys.AZURE_OPENAI_CHAT_MODEL.value),
                temperature=temperature or float(self.get_env_variable(EnvKeys.AZURE_OPENAI_TEMPERATURE.value)),
                verbose=verbose if verbose is not None else self.get_env_variable(EnvKeys.AZURE_OPENAI_VERBOSE.value),
                azure_openai_api_version=azure_openai_api_version or self.get_env_variable(EnvKeys.AZURE_OPENAI_API_VERSION.value),
                azure_endpoint=azure_openai_base_url or self.get_env_variable(EnvKeys.AZURE_OPENAI_BASE_URL.value)
            )
            logger.debug(f"Loaded LLM configuration: {config}")
            return config
        except Exception as e:
            logger.error(f"Failed to initialize LLM configuration: {str(e)}")
            raise OpenAILLMException(f"Invalid configuration: {str(e)}")

    def _setup_llm(self) -> None:
        """
        Set up the ChatOpenAI instance.

        Raises:
            OpenAILLMException: If LLM initialization fails.
        """
        try:
            self._llm = AzureChatOpenAI(
                azure_deployment=self.config.azure_chat_model,
                model=self.config.azure_chat_model,
                api_version=self.config.azure_openai_api_version, 
                azure_endpoint=self.config.azure_endpoint,
                api_key=self.config.azure_api_key,
                temperature=self.config.temperature,
                timeout=45,
                streaming=True,
                max_retries=2  # Retry failed requests automatically
            )
            # Note: Connection verification happens on first use via health_check or actual invoke
            logger.info("ChatOpenAI model created successfully with 45s timeout")
        except Exception as e:
            logger.error(f"Failed to create ChatOpenAI model: {str(e)}")
            logger.debug(traceback.format_exc())
            raise OpenAILLMException(f"Failed to initialize ChatOpenAI: {str(e)}")

    async def _verify_connection(self) -> None:
        """
        Verify the LLM by making a simple call.

        Raises:
            OpenAILLMException: If verification fails.
        """
        try:
            response = await self._llm.ainvoke([HumanMessage(content="test")])
            if not (response and response.content):
                raise OpenAILLMException("Invalid response during LLM verification")
        except Exception as e:
            logger.error(f"LLM verification failed: {str(e)}")
            raise OpenAILLMException(f"LLM verification failed: {str(e)}")

    @contextmanager
    def _log_operation(self, operation: str):
        """
        Context manager to log the start and end of an operation.

        Args:
            operation: Name of the operation being performed.
        """
        logger.info(f"Starting {operation}")
        try:
            yield
            logger.info(f"Completed {operation}")
        except Exception as e:
            logger.error(f"Error during {operation}: {str(e)}")
            logger.debug(traceback.format_exc())
            raise

    def _log_response_safely(self, response: Any, max_length: int = 500) -> None:
        """Safely log the response with length limiting."""
        with self._log_operation("logging response"):
            try:
                response_str = str(response)
                if len(response_str) > max_length:
                    response_str = response_str[:max_length] + "... [truncated]"
                safe_response = response_str.encode('utf-8', errors='replace').decode('utf-8')
                logger.info(f"LLM Response: {safe_response}")
            except Exception as e:
                logger.warning(f"Could not log LLM response: {str(e)}")

    def _log_usage_stats(self, stats: LLMUsageStats) -> None:
        """Log usage statistics."""
        logger.info(f"Token Usage - Total: {stats.total_tokens}, "
                   f"Prompt: {stats.prompt_tokens}, "
                   f"Completion: {stats.completion_tokens}, "
                   f"Cost: ${stats.total_cost:.6f}")

    def _extract_usage_from_response(self, response) -> LLMUsageStats:
        """Extract usage statistics from Azure OpenAI response metadata."""
        try:
            metadata = getattr(response, 'response_metadata', {})
            token_usage = metadata.get('token_usage', {})
            
            return LLMUsageStats(
                total_tokens=token_usage.get('total_tokens', 0),
                prompt_tokens=token_usage.get('prompt_tokens', 0),
                completion_tokens=token_usage.get('completion_tokens', 0),
                total_cost=0.0  # Azure doesn't provide cost in response
            )
        except Exception as e:
            logger.warning(f"Could not extract usage stats: {e}")
            return LLMUsageStats(0, 0, 0, 0.0)

    async def invoke_text(self, prompt: str) -> LLMResponse:
        """
        Simple text invocation.

        Args:
            prompt: User prompt
            
        Returns:
            LLMResponse with text content
        """
        try:
            response = await self._llm.ainvoke(prompt)
            # usage_stats = self._extract_usage_from_response(response)
            
            # self._log_usage_stats(usage_stats)
            self._log_response_safely(response.content)
            
            return LLMResponse(
                content=response.content,
                usage_stats=None,
                response_format=LLMResponseFormat.TEXT,
                model_name=self.config.azure_chat_model
            )
        except Exception as e:
            logger.error(f"Error in text invocation: {str(e)}")
            raise OpenAILLMException(f"Text invocation failed: {str(e)}")

    async def invoke_structured(
        self, 
        prompt: str, 
        schema: Type[BaseModel]
    ) -> LLMResponse:
        """
        Invoke with structured output using Pydantic schema.
        
        Args:
            prompt: User prompt
            schema: Pydantic schema for structured output
            system_message: Optional system message
            
        Returns:
            LLMResponse with structured content
        """
        try:
            structured_llm = self._llm.with_structured_output(schema)
            
            response = await structured_llm.ainvoke(prompt)
            # usage_stats = self._extract_usage_from_response(response)
            
            # self._log_usage_stats(usage_stats)
            self._log_response_safely(response)
            
            return LLMResponse(
                content=response,
                usage_stats=None,
                response_format=LLMResponseFormat.STRUCTURED,
                model_name=self.config.azure_chat_model
            )
        except Exception as e:
            logger.error(f"Error in structured invocation: {str(e)}")
            raise OpenAILLMException(f"Structured invocation failed: {str(e)}")

    async def invoke_with_image(
        self,
        prompt: str,
        image_base64: str,
        schema: Optional[Type[BaseModel]] = None
    ) -> LLMResponse:
        """
        Invoke with image input and optional structured output.
        
        Args:
            prompt: Text prompt to accompany the image
            image_base64: base64-encoded image string (data:image/jpeg;base64,...)
            schema: Optional Pydantic schema for structured output
            
        Returns:
            LLMResponse with structured or text content
        """
        try:
            # Create message with image
            message_content = [
                {"type": "text", "text": prompt},
                {
                    "type": "image_url",
                    "image_url": {"url": image_base64, "detail": "high"}
                }
            ]
            
            message = HumanMessage(content=message_content)
            
            if schema:
                structured_llm = self._llm.with_structured_output(schema)
                llm_to_use = structured_llm
                response_format = LLMResponseFormat.STRUCTURED
            else:
                llm_to_use = self._llm
                response_format = LLMResponseFormat.TEXT
            
            response = await llm_to_use.ainvoke([message])
            print(response)
            # usage_stats = self._extract_usage_from_response(response)
            
            # self._log_usage_stats(usage_stats)
            self._log_response_safely(response)
            
            # Extract content based on response type
            if schema:
                content = response
            else:
                content = response.content if hasattr(response, 'content') else str(response)
            
            return LLMResponse(
                content=content,
                usage_stats=None,
                response_format=response_format,
                model_name=self.config.azure_chat_model
            )
        except Exception as e:
            logger.error(f"Error in image invocation: {str(e)}")
            raise OpenAILLMException(f"Image invocation failed: {str(e)}")

    async def invoke_with_template(
        self,
        template: Union[PromptTemplate, ChatPromptTemplate],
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
        try:
            chain = template | self._llm
            
            response = await chain.ainvoke(input_values)
            # usage_stats = self._extract_usage_from_response(response)
            
            text_content = response.content if hasattr(response, "content") else str(response)
            
            # self._log_usage_stats(usage_stats)
            self._log_response_safely(text_content)
            
            if output_parser:
                try:
                    parsed_content = output_parser.parse(text_content)
                    response_format = LLMResponseFormat.STRUCTURED
                    content = parsed_content
                except Exception as parse_error:
                    logger.error(f"Output parsing failed: {str(parse_error)}")
                    raise OpenAILLMException(f"Output parsing failed: {str(parse_error)}")
            else:
                content = text_content
                response_format = LLMResponseFormat.TEXT
            
            return LLMResponse(
                content=content,
                usage_stats=None,
                response_format=response_format,
                model_name=self.config.azure_chat_model
            )
        except Exception as e:
            logger.error(f"Error in template invocation: {str(e)}")
            raise OpenAILLMException(f"Template invocation failed: {str(e)}")
            
    def _create_llm_model(self) -> AzureChatOpenAI:
        """
        Create and configure the Azure OpenAI LLM model.
        
        Returns:
            AzureChatOpenAI: Configured LLM model
        """
        self._setup_llm()
        return self._llm
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check if the LLM is healthy by making a simple call.

        Returns:
            Health status information
        """
        try:
            response = await self._llm.ainvoke([HumanMessage(content="test")])
            is_healthy = bool(response and response.content)
            
            return {
                "service": self.__class__.__name__,
                "status": "healthy" if is_healthy else "unhealthy",
                "model": self.config.azure_chat_model,
                "temperature": self.config.temperature,
                "initialized": True
            }
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return {
                "service": self.__class__.__name__,
                "status": "unhealthy",
                "model": self.config.azure_chat_model,
                "error": str(e),
                "initialized": False
            }

    @property
    def model_name(self) -> str:
        """Get current model name."""
        return self.config.azure_chat_model

    @property
    def temperature(self) -> float:
        """Get current temperature."""
        return self.config.temperature

    def get_config_info(self) -> Dict[str, Any]:
        """
        Get current configuration information.

        Returns:
            Dict[str, Any]: Configuration details.
        """
        return {
            "model": self.config.azure_chat_model,
            "temperature": self.config.temperature,
            "verbose": self.config.verbose,
            "api_key_set": bool(self.config.azure_api_key)
        }
    
    async def cleanup(self) -> None:
        """
        Cleanup resources including closing all HTTP client sessions.
        """
        try:
            if self._llm is not None:
                if hasattr(self._llm, 'client') and self._llm.client:
                    if hasattr(self._llm.client, 'close'):
                        if callable(self._llm.client.close):
                            await self._llm.client.close()
                            logger.info("Closed LLM client connection")
                
                self._llm = None
            
            logger.info(f"{self.__class__.__name__} cleanup completed")
        except Exception as e:
            logger.error(f"{self.__class__.__name__} cleanup failed: {e}")