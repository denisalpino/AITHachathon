import os
import yaml
from pathlib import Path
from typing import Any, Literal, TypeVar
from jinja2 import Environment, FileSystemLoader, BaseLoader

from pydantic import BaseModel
from fastmcp import Client
from langchain_core.language_models.llms import BaseLLM
from langchain_core.language_models.chat_models import BaseChatModel
from langchain.schema import AIMessage, HumanMessage, SystemMessage

# from core.settings import settings
# from core.logging import setup_logger
from backend.ai.agents.utils.structured_llm import StructuredLLM
from utils.model_parsing import model_signature
from utils.fetch_tools import fetch_tools, format_tools_description


T = TypeVar("T", bound=BaseModel)
W = TypeVar("W", bound=BaseLLM | BaseChatModel)


class BaseAgent():
    """
    A base agent class for creating AI assistants with structured output support,
    template-based prompt management, and tool integration capabilities.

    This class provides a foundation for building specialized AI agents that can
    handle both chat and completion modes, support various output formats (plain text,
    code, or Pydantic models), and integrate with external tools through MCP servers.

    Features include:
    - Dynamic prompt loading and templating with Jinja2
    - Support for both chat history and placeholder-based inputs
    - Automatic schema validation and formatting for structured outputs
    - Tool discovery and integration from MCP servers
    - Async-friendly design with comprehensive lifecycle management
    """
    BASE_PROMPT = "You are a helpful assistant!"

    def __init__(
        self,
        agent_name: str,
        llm_wrapper: type[W],
        mode: Literal["chat", "completion"],
        output_type: Literal["plain_text", "code", "pydantic", "json"] = "plain_text",
        schema: type[T] | None = None,
        schema_extraction: Literal["native", "manual"] = "manual"
    ):
        """
        Initialize a new BaseAgent instance with specified configuration parameters.

        This constructor sets up the agent's core components including prompt templates,
        LLM configuration, and output handling. It validates configuration consistency
        and prepares the agent for subsequent tool initialization and operation.

        Args:
            agent_name: Unique identifier for the agent, used to locate configuration
                       and template files in the prompts directory.
            llm_wrapper: LangChain LLM wrapper class (e.g., ChatOpenAI) that implements
                        the BaseLLM interface for model interactions.
            mode: Determines the API interaction mode - 'chat' for message-based
                  interactions or 'completion' for prompt-based interactions.
            output_type: Specifies the output parsing strategy - 'plain_text' for raw text,
                        'code' for code extraction from markdown blocks,
                        'pydantic' for structured data validation against a schema, or
                        'json' for structured output without validation or patching.
            schema: Pydantic model class for validation and structured output generation.
                   Required only when output_type is 'pydantic'.
            schema_extraction: Method for handling structured outputs - 'native' uses the
                              LLM's built-in with_structured_output() method when available,
                              'manual' uses the custom StructuredLLM wrapper.

        Raises:
            ValueError: If schema is provided without output_type='pydantic' or vice versa,
                       or if the specified agent configuration directory doesn't exist.
            FileNotFoundError: If required template files specified in config.yaml are missing.
            yaml.YAMLError: If the agent's config.yaml file contains invalid YAML syntax.
        """
        if schema and output_type != "pydantic" or output_type == "pydantic" and not schema:
            raise ValueError(f"{schema=} when {output_type}. ")

        self.agent_name = agent_name
        self.output_type = output_type
        self.mode = mode
        self.schema = schema
        self.schema_extraction = schema_extraction
        # Here we are tied to the current project structure because we
        # assume that agents are configured
        # in the folder `../prompts/<agent_name>/config.yaml`.
        self.agent_dir = Path(__file__).parent.parent / "prompts" / agent_name
        self.config = self._load_config()

        # Store original system template before adding tools description
        self.system_template = self._load_template("system")
        self._original_system_template = self.system_template

        self.user_template = self._load_template("user")
        self.chat_template = self._load_template("chat_template")

        # Initialize tools
        self.tools = None
        self.tools_initialized = False

        self.llm = self._prebuild_llm(llm_wrapper)

    @classmethod
    async def create(
        cls,
        agent_name: str,
        llm_wrapper: type[W],
        mode: Literal["chat", "completion"],
        output_type: Literal["plain_text", "code", "pydantic", "json"] = "plain_text",
        schema: type[T] | None = None,
        schema_extraction: Literal["native", "manual"] = "manual"
    ) -> 'BaseAgent':
        """
        Asynchronously create and initialize a fully configured agent instance.

        This factory method constructs an agent instance and automatically initializes
        any tools specified in the agent's configuration. It provides a convenient way
        to ensure the agent is fully ready for operation before use.

        Args:
            agent_name: Unique identifier for locating agent configuration and templates.
            llm_wrapper: LangChain LLM wrapper class for model interactions.
            mode: API interaction mode - 'chat' or 'completion'.
            output_type: Output parsing strategy - 'plain_text', 'code', 'pydantic', or 'json'.
            schema: Pydantic model class for structured validation (if output_type='pydantic').
            schema_extraction: Method for structured output handling - 'native' or 'manual'.

        Returns:
            A fully initialized BaseAgent instance with tools loaded and system prompt updated.

        Raises:
            ValueError: If configuration inconsistencies are detected.
            RuntimeError: If tool initialization fails due to network or server issues.
            FileNotFoundError: If required template files are missing.

        Examples:
            >>> agent = await BaseAgent.create(
            ...     "job_extractor",
            ...     ChatOpenAI,
            ...     mode="chat",
            ...     output_type="pydantic",
            ...     schema=VacancyData
            ... )
            >>> result = agent.invoke({"description": "Python developer needed"})
        """
        agent = cls(agent_name, llm_wrapper, mode, output_type, schema, schema_extraction)
        await agent._initialize_tools()
        return agent

    def _load_config(self) -> dict:
        """
        Load and parse the agent's YAML configuration file with environment variable support.

        This method reads the agent's config.yaml file, renders it with Jinja2 to resolve
        any environment variable references, and returns the parsed configuration as a dictionary.

        Returns:
            Dictionary containing the agent's configuration parameters.

        Raises:
            FileNotFoundError: If the config.yaml file doesn't exist in the agent's directory.
            yaml.YAMLError: If the YAML content is malformed or cannot be parsed.
            Jinja2.TemplateError: If the config.yaml contains invalid template syntax.
        """
        env = Environment(loader=FileSystemLoader(self.agent_dir))
        template = env.get_template("config.yaml")
        rendered = template.render(env=os.environ)
        return yaml.safe_load(rendered)

    def _load_template(self, template_type: str) -> str:
        """
        Load a template file from the agent's directory based on configuration.

        This method reads template files (system, user, or chat_template) as specified
        in the agent's configuration. If no template is configured for a given type,
        it returns an empty string.

        Args:
            template_type: Type of template to load - 'system', 'user', or 'chat_template'.

        Returns:
            String content of the template file, or empty string if not configured.

        Raises:
            FileNotFoundError: If a configured template file doesn't exist.
            OSError: If there's an error reading the template file.
        """
        template_name = self.config["prompts"].get(template_type)
        if not template_name:
            return ""

        template_path = self.agent_dir / template_name
        with open(template_path, encoding="utf-8") as f:
            return f.read()

    def _render_template(self, template: str, placeholders: dict) -> str:
        """
        Render a template string with provided placeholder values using Jinja2.

        This method processes a template string by substituting placeholder variables
        with their corresponding values from the provided dictionary. It handles both
        simple variable substitution and more complex Jinja2 template logic.

        Args:
            template: Template string containing placeholder variables in Jinja2 syntax.
            placeholders: Dictionary mapping placeholder names to their values.

        Returns:
            Rendered template string with all placeholders substituted.

        Examples:
            >>> self._render_template("Hello {{ name }}!", {"name": "World"})
            "Hello World!"
        """
        if not template:
            return ""
        env = Environment(loader=BaseLoader()).from_string(template)
        return env.render(**placeholders)

    def _render_system_prompt(self, placeholders: dict) -> str:
        """
        Render the system prompt template with automatic schema inclusion if needed.

        This method processes the system template with provided placeholders and
        automatically includes a formatted schema representation if the agent is
        configured for structured output and no explicit 'schema' placeholder is provided.

        Args:
            placeholders: Dictionary of placeholder values for template rendering.

        Returns:
            Fully rendered system prompt with schema included if applicable.
        """
        placeholders = placeholders.copy()
        if self.schema and 'schema' not in placeholders:
            placeholders['schema'] = self._prettify_schema()
        return self._render_template(self.system_template, placeholders)

    def _prettify_schema(self) -> str:
        """
        Convert a Pydantic model schema into a human-readable formatted string.

        This method generates a clean, formatted representation of a Pydantic model's
        structure suitable for inclusion in prompts. It shows field names, types, and
        relationships in a JSON-like format without detailed descriptions.

        Returns:
            Formatted string representation of the model schema.

        Examples:
            >>> class User(BaseModel):
            ...     name: str
            ...     age: int
            >>> self._prettify_schema(User)
            '{\n  "name": str,\n  "age": int\n}'
        """
        if not self.schema:
            return ""
        return model_signature(self.schema, include_descriptions=False)

    def _prepare_completion_prompt(self, placeholders: dict) -> str:
        """
        Prepare a combined prompt for completion mode using available templates.

        This method constructs a single prompt string for completion mode by combining
        system and user templates. If a chat_template is configured, it uses that to
        structure the combination; otherwise, it simply concatenates the templates.

        Args:
            placeholders: Dictionary of values to substitute in both system and user templates.

        Returns:
            Combined prompt string ready for completion API calls.

        Raises:
            Jinja2.TemplateError: If any template contains invalid syntax.
        """
        system_content = self._render_system_prompt(placeholders)
        user_content = self._render_template(self.user_template, placeholders)

        if self.chat_template:
            # Use chat template to combine system and user prompts
            combined = self._render_template(self.chat_template, {
                "system_prompt": system_content,
                "user_prompt": user_content
            })
        else:
            # Fallback: concatenate system and user prompts
            combined = f"{system_content}\n\n{user_content}"

        return combined

    def _prepare_chat_messages(self, input: dict | list, placeholders: dict | None = None) -> list:
        """
        Prepare a list of chat messages for chat mode interactions.

        This method processes input data to create a properly formatted list of
        LangChain message objects. It handles both chat history (list of messages)
        and placeholder dictionary inputs, rendering templates as needed.

        Args:
            input: Either a list of existing chat messages (for continuity) or a
                  dictionary of placeholder values (for new conversations).
            placeholders: Additional placeholder values (used only when input is a list).

        Returns:
            List of LangChain message objects (SystemMessage and HumanMessage) ready for the LLM.

        Examples:
            >>> self._prepare_chat_messages(
                [HumanMessage(content="Hi"), AIMessage(content="Hi! How are you?")],
                {"user_input": "tired a bit"}
            )
            [
                HumanMessage(content="Hi"),
                AIMessage(content="Hi! How are you?"),
                HumanMessage(content="Context: The user greets, so I asked how he was doing. Current message: 'tired a bit'")
            ]
        """
        if isinstance(input, list):
            # Input is chat history
            chat_history = input
            user_content = self._render_template(self.user_template, placeholders or {})
            return chat_history + [HumanMessage(content=user_content)]
        else:
            # Input is placeholders dictionary
            placeholders = input
            system_content = self._render_system_prompt(placeholders)
            user_content = self._render_template(self.user_template, placeholders)

            messages = []
            if system_content:
                messages.append(SystemMessage(content=system_content))
            if user_content:
                messages.append(HumanMessage(content=user_content))

            return messages

    def _prepare_input(self, input: dict | list, **kwargs) -> Any:
        """
        Prepare input data for the LLM based on agent mode and input type.

        This method serves as the unified entry point for processing all types of
        input data, handling the differences between chat and completion modes,
        and between chat history and placeholder-based inputs.

        Args:
            input: Either a dictionary of placeholders or a list of chat messages.
            **kwargs: Additional keyword arguments, including 'placeholders' for
                     chat history scenarios.

        Returns:
            Processed input appropriate for the current mode - either a string
            (for completion mode) or a list of messages (for chat mode).

        Raises:
            ValueError: If completion mode is used with chat history input.
        """
        placeholders = kwargs.pop("placeholders", {}) if isinstance(input, list) else input

        if self.mode == "completion":
            if isinstance(input, list):
                # For completion mode with chat history, we need to convert to text
                raise ValueError(
                    "Completion mode doesn't support chat history. "
                    "Use dictionary input instead."
                )
            return self._prepare_completion_prompt(placeholders)
        else:
            # Chat mode
            return self._prepare_chat_messages(input, placeholders)

    def _prebuild_llm(self, llm_wrapper: type[W]):
        """
        Configure and initialize the LLM instance with optional structured output support.

        This method creates the LLM instance using configuration parameters and
        optionally wraps it with structured output capabilities based on the agent's
        configuration. It handles both native LangChain structured output and
        custom StructuredLLM wrapper approaches.

        Args:
            llm_wrapper: LangChain LLM wrapper class to instantiate.

        Returns:
            Configured LLM instance, potentially wrapped with structured output support.

        Raises:
            ValueError: If native structured output is requested but not supported by the LLM.
        """
        # Configuring LLM
        llm_config = self.config.get("llm", {})
        llm = llm_wrapper(**llm_config)

        # Handle structured output based on schema_extraction mode
        if self.output_type == "pydantic" and self.schema:
            if self.schema_extraction == "native":
                # Use native structured output if available
                if hasattr(llm, 'with_structured_output'):
                    llm = llm.with_structured_output(self.schema)
                else:
                    raise ValueError(
                        f"The LLM wrapper {llm_wrapper.__name__} does not support "
                        "native structured output. Use schema_extraction='manual' instead."
                    )
            else:  # manual
                # Use our custom StructuredLLM wrapper
                llm = StructuredLLM(llm, self.schema, self.output_type)
        elif self.output_type in ("code", "json"):
            # Always use StructuredLLM for code extraction
            llm = StructuredLLM(llm, self.schema, self.output_type)

        return llm

    async def _initialize_tools(self):
        """
        Initialize tools from MCP server and update system prompt with tool descriptions.

        This method discovers available tools from a configured MCP server, filters them
        based on the agent's configuration, formats their descriptions, and updates the
        system prompt to include information about available tools.

        Raises:
            ValueError: If MCP server URL is not configured but tools are requested.
            Exception: If tool discovery or initialization fails for any reason.
        """
        if self.tools_initialized:
            return

        tool_names = self.config.get("tools", [])
        if not tool_names:
            self.tools_initialized = True
            return

        try:
            # Get MCP server URL from config
            mcp_config = self.config.get("mcp", {})
            # TODO: Get mcp url from settings.mcp_url
            server_url = mcp_config.get("server_url")

            if not server_url:
                raise ValueError("MCP server URL is not configured!")

            # Fetch tools from MCP server using imported function
            async with Client(server_url) as client:
                self.tools = await fetch_tools(server_url, include=tool_names)

            # Format tools description using imported function
            tools_description = format_tools_description(self.tools)

            # Update system template with tools description
            if tools_description:
                self.system_template = (
                    f"{self._original_system_template}\n\n"
                    f"Available tools:\n{tools_description}"
                )

            self.tools_initialized = True

        except Exception as e:
            raise Exception(f"Failed to initialize tools: {str(e)}")

    def invoke(self, input: dict | list, **kwargs):
        """
        Synchronously invoke the agent with input data and return the result.

        This is the primary method for interacting with the agent. It processes
        input data according to the agent's configuration, sends it to the LLM,
        and returns the processed response.

        Args:
            input: Either a dictionary of placeholder values or a list of chat messages.
            **kwargs: Additional arguments to pass to the LLM's invoke method.

        Returns:
            Processed response from the LLM, format depends on output_type configuration.

        Raises:
            RuntimeError: If tools are configured but not initialized.
            ValueError: If input format is incompatible with current mode.
        """
        prepared_input = self._prepare_input(input, **kwargs)
        return self.llm.invoke(prepared_input, **kwargs)

    async def ainvoke(self, input: dict | list, **kwargs):
        """
        Asynchronously invoke the agent with input data and return the result.

        This method provides an async interface for agent interactions, suitable for
        use in asynchronous applications and frameworks.

        Args:
            input: Either a dictionary of placeholder values or a list of chat messages.
            **kwargs: Additional arguments to pass to the LLM's ainvoke method.

        Returns:
            Processed response from the LLM, format depends on output_type configuration.

        Raises:
            RuntimeError: If tools are configured but not initialized.
            ValueError: If input format is incompatible with current mode.
        """
        prepared_input = self._prepare_input(input, **kwargs)
        return await self.llm.ainvoke(prepared_input, **kwargs)

    def batch(self, inputs: list[dict | list], **kwargs):
        """
        Process multiple inputs in a batch and return collected results.

        This method enables efficient processing of multiple inputs in a single call,
        leveraging the LLM's batch processing capabilities where available.

        Args:
            inputs: List of input data items (each either a dictionary or message list).
            **kwargs: Additional arguments to pass to the LLM's batch method.

        Returns:
            List of processed responses corresponding to each input item.

        Raises:
            RuntimeError: If tools are configured but not initialized.
            ValueError: If any input format is incompatible with current mode.
        """
        prepared_inputs = [self._prepare_input(input, **kwargs) for input in inputs]
        return self.llm.batch(prepared_inputs, **kwargs)

    async def abatch(self, inputs: list[dict | list], **kwargs):
        """
        Asynchronously process multiple inputs in a batch and return collected results.

        This method provides an async interface for batch processing, suitable for
        high-throughput asynchronous applications.

        Args:
            inputs: List of input data items (each either a dictionary or message list).
            **kwargs: Additional arguments to pass to the LLM's abatch method.

        Returns:
            List of processed responses corresponding to each input item.

        Raises:
            RuntimeError: If tools are configured but not initialized.
            ValueError: If any input format is incompatible with current mode.
        """
        prepared_inputs = [self._prepare_input(input, **kwargs) for input in inputs]
        return await self.llm.abatch(prepared_inputs, **kwargs)

    def stream(self, input: dict | list, **kwargs):
        """
        Stream responses from the LLM for real-time processing.

        This method enables streaming responses from the LLM, returning an iterator
        that yields response chunks as they are generated. Useful for real-time
        applications and progressive UI updates.

        Args:
            input: Either a dictionary of placeholder values or a list of chat messages.
            **kwargs: Additional arguments to pass to the LLM's stream method.

        Returns:
            Iterator that yields response chunks as they are generated.

        Raises:
            RuntimeError: If tools are configured but not initialized.
            ValueError: If input format is incompatible with current mode.
        """
        prepared_input = self._prepare_input(input, **kwargs)
        return self.llm.stream(prepared_input, **kwargs)

    def astream(self, input: dict | list, **kwargs):
        """
        Asynchronously stream responses from the LLM for real-time processing.

        This method provides an async interface for streaming responses, suitable for
        asynchronous applications that need to process responses as they become available.

        Args:
            input: Either a dictionary of placeholder values or a list of chat messages.
            **kwargs: Additional arguments to pass to the LLM's astream method.

        Returns:
            Async iterator that yields response chunks as they are generated.

        Raises:
            RuntimeError: If tools are configured but not initialized.
            ValueError: If input format is incompatible with current mode.
        """
        prepared_input = self._prepare_input(input, **kwargs)
        return self.llm.astream(prepared_input, **kwargs)
