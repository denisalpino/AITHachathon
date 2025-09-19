"""
Structured Output Parser for Langchain Integration.

This module provides a decorator and wrapper class that seamlessly integrate
structured output parsing with Langchain's LLM methods, supporting both Pydantic
models and code extraction formats.

The structured_output decorator and StructuredLLM class resolve common
LLM output parsing challenges by providing automatic format detection,
validation, and transformation of LLM responses into structured data formats.

Features:
    ✅ Automatic parsing of both synchronous and asynchronous LLM methods
    ✅ Dual output format support: Pydantic models and code extraction
    ✅ Comprehensive type handling: strings, lists, AIMessage objects
    ✅ Memory-efficient batch processing with consistent parsing
    ✅ Seamless Langchain integration without code modifications
    ✅ Dynamic schema and output type switching capabilities

Basic Usage:
    ```python
    from structured_output import structured_output, StructuredLLM
    from pydantic import BaseModel

    # Using the decorator directly
    @structured_output(schema=UserModel, output_type="pydantic")
    def get_structured_data(query: str) -> UserModel:
        return llm.invoke(query)

    # Using the wrapper class
    structured_llm = StructuredLLM(llm, schema=UserModel)
    result = structured_llm.invoke("Get user data")

    # Dynamic output type switching
    code_llm = structured_llm.with_output_type("code")
    code_result = code_llm.invoke("Write a Python function")
    ```

Supported Output Formats:
    - "pydantic": Validates and parses responses using Pydantic models
    - "code": Extracts code from markdown code blocks (```) or uses raw text

Technical Specifications:
    - Input type support: str, List[str], AIMessage, List[AIMessage]
    - Method support: invoke, ainvoke, batch, abatch
    - Pydantic model validation with comprehensive error handling
    - Code extraction with markdown block parsing
    - Automatic content normalization and preprocessing
    - Full type annotation support with generic typing

Note:
    This module is designed for production use with Langchain-based LLM applications.
    For "pydantic" mode, a valid Pydantic model must be provided. All type annotations
    are strictly enforced for development safety and code quality.
"""


import inspect
import re
from collections.abc import Callable
from typing import Any, Generic, Literal, TypeVar, cast, overload

from langchain.output_parsers import PydanticOutputParser, JsonOutputParser
from langchain.schema import AIMessage
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


@overload
def structured_output(
    schema: type[T], output_type: Literal["pydantic"] = "pydantic"
) -> Callable[[Callable[..., Any]], Callable[..., T]]:
    ...


@overload
def structured_output(
    schema: None = None, output_type: Literal["code"] = "code"
) -> Callable[[Callable[..., Any]], Callable[..., str]]:
    ...

@overload
def structured_output(
    schema: None = None, output_type: Literal["json"] = "json"
) -> Callable[[Callable[..., Any]], Callable[..., dict]]:
    ...


def structured_output( # noqa: C901
    schema: type[T] | None = None,
    output_type: Literal["code", "pydantic", "json"] = "pydantic",
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Decorator for parsing LLM outputs into structured formats.

    Supports both synchronous and asynchronous methods, and handles various
    output types including strings, lists, and AIMessage objects.

    Args:
        schema: Pydantic model for validation (required for output_type="pydantic")
        output_type: Parsing type - "code" for code extraction or "pydantic" for model validation

    Returns:
        Decorated function that returns parsed structured output

    Raises:
        ValueError: If output_type is "pydantic" but no schema is provided
    """
    if output_type == "pydantic" and schema is None:
        raise ValueError("Schema must be provided for pydantic output type")

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]: # noqa: C901
        parser: PydanticOutputParser | None = None
        if output_type == "pydantic" and schema is not None:
            parser = PydanticOutputParser(pydantic_object=schema)
        elif output_type == "json":
            parser = JsonOutputParser(pydantic_object=schema)

        def parse_content(content: str) -> Any: # noqa: ANN401
            """Parse content based on output type."""
            if output_type == "code":
                code_pattern = r"```(?:\w+)?\n(.*?)```"
                matches = re.findall(code_pattern, content, re.DOTALL)
                return matches[0].strip() if matches else content.strip()
            else:
                if parser is None:
                    raise ValueError("Parser not initialized")
                return parser.parse(content)

        async def async_wrapper(*args: Any, **kwargs: Any) -> Any: # noqa: ANN401
            result = await func(*args, **kwargs)
            return process_result(result)

        def sync_wrapper(*args: Any, **kwargs: Any) -> Any: # noqa: ANN401
            result = func(*args, **kwargs)
            return process_result(result)

        def process_result(result: Any) -> Any: # noqa: ANN401
            """Process different output formats."""
            if isinstance(result, str):
                return parse_content(result)
            elif isinstance(result, list):
                return [process_item(item) for item in result]
            elif isinstance(result, AIMessage):
                return process_aimessage(result)
            else:
                return result

        def process_item(item: Any) -> Any: # noqa: ANN401
            """Process individual items in a list."""
            if isinstance(item, str):
                return parse_content(item)
            elif isinstance(item, AIMessage):
                return process_aimessage(item)
            else:
                return item

        def process_aimessage(message: AIMessage) -> Any: # noqa: ANN401
            """Process AIMessage objects."""
            content = message.content
            if not isinstance(content, str):
                content = str(content)

            parsed = parse_content(content)
            #if output_type == "pydantic":
            #    return parsed
            #else:
            return AIMessage(
                content=parsed, additional_kwargs=message.additional_kwargs
            )

        if inspect.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


class StructuredLLM(Generic[T]): # noqa: UP046
    """
    Wrapper for LLM with structured output support.

    Decorates LLM methods to automatically parse outputs into structured formats.
    Supports both synchronous and asynchronous methods.

    Args:
        llm: Langchain LLM object
        schema: Pydantic model for validation (optional)
        output_type: Parsing type - "code" or "pydantic" (default: "pydantic")

    Raises:
        ValueError: If output_type is "pydantic" but no schema is provided
    """

    def __init__(
        self,
        llm: Any, # noqa: ANN401
        schema: type[T] | None = None,
        output_type: Literal["code", "pydantic", "json"] = "pydantic",
    ) -> None:
        """
        Initialize StructuredLLM wrapper.

        Args:
            llm: Langchain LLM object (e.g. ChatOpenAI), VLLMOpenAI, etc.)
            schema: Pydantic model for validation (required for output_type="pydantic")
            output_type: Parsing type - "code", "pydantic", "json" (default: "pydantic")
        """
        self.llm = llm
        self.schema = schema
        self.output_type = output_type
        self._decorate_methods()

    def _decorate_methods(self) -> None:
        """Decorate LLM methods for structured output."""
        methods_to_decorate = ["invoke", "ainvoke", "batch", "abatch"]

        for method_name in methods_to_decorate:
            if hasattr(self.llm, method_name):
                original_method = getattr(self.llm, method_name)

                if self.output_type == "pydantic":
                    if self.schema is None:
                        raise ValueError("Schema must be provided for pydantic output type")

                    decorator = cast(
                        Callable[[Callable[..., Any]], Callable[..., T]],
                        structured_output(schema=self.schema, output_type=self.output_type),
                    )
                elif self.output_type == "json":
                    decorator = cast(
                        Callable[[Callable[..., Any]], Callable[..., dict]],
                        structured_output(schema=None, output_type=self.output_type),
                    )
                else:
                    decorator = cast(
                        Callable[[Callable[..., Any]], Callable[..., str]],
                        structured_output(schema=None, output_type=self.output_type),
                    )

                decorated_method = decorator(original_method)
                setattr(self, method_name, decorated_method)

    def __getattr__(self, name: str) -> Any: # noqa: ANN401
        """Proxy attribute access to the underlying LLM."""
        return getattr(self.llm, name)

    # BUG: Fix bug with typing (occures during linting)
    def with_schema(self, schema: type[T]) -> "StructuredLLM[T]":
        """
        Create a new StructuredLLM instance with a different schema.

        Useful for reusing the same LLM with different output schemas.

        Args:
            schema: New Pydantic model for validation

        Returns:
            New StructuredLLM instance with the specified schema
        """
        return StructuredLLM[T](
            self.llm, schema, cast(Literal["code", "pydantic"], self.output_type)
        )
    # BUG: Fix bug with typing (occures during linting)
    def with_output_type(self, output_type: Literal["code", "pydantic"]) -> "StructuredLLM[T]":
        """
        Create a new StructuredLLM instance with a different output type.

        Args:
            output_type: New output type - "code" or "pydantic"

        Returns:
            New StructuredLLM instance with the specified output type
        """
        return StructuredLLM[T](self.llm, self.schema, output_type)
