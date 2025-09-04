"""
LangGraph with LangFuse Tracing Example.

This script demonstrates how to integrate LangGraph agents with LangFuse for comprehensive
tracing and monitoring of AI agent workflows. It showcases the complete setup for:

1. LangFuse client initialization and configuration
2. LangGraph ReAct agent creation with tool integration
3. Real-time tracing of agent execution and decision-making
4. Structured logging integration with async operations

The example creates a simple math agent that can perform addition operations,
demonstrating how LangFuse captures the agent's reasoning process, tool usage,
and performance metrics.

Key Features Demonstrated:
- ✅ LangFuse tracing integration with LangGraph
- ✅ ReAct agent pattern with structured tools
- ✅ Async event streaming from agent execution
- ✅ Comprehensive logging and monitoring setup
- ✅ YandexGPT integration via OpenAI-compatible interface

Prerequisites:
- Yandex Cloud account with foundation models access
- LangFuse instance running (via docker-compose)
- Environment variables configured in settings
- Required packages: langfuse, langchain-openai, langgraph, langchain-core

Usage:
    cd backend
    uv run python scripts/langgraph_with_langfuse_tracing_example.py

Expected Output:
    Real-time streaming of agent events including:
    - Agent reasoning and thought process
    - Tool execution and results
    - Final response generation
    - Complete trace data in LangFuse dashboard

Technical Details:
- Uses LangGraph's create_react_agent for ReAct pattern implementation
- Integrates LangFuse CallbackHandler for comprehensive tracing
- Demonstrates async event streaming with astream()
- Shows proper tool definition using StructuredTool
- Compatible with YandexGPT models through OpenAI interface

For more information:
- LangFuse Documentation: https://langfuse.com/docs
- LangGraph Agents: https://langchain-ai.github.io/langgraph/tutorials/introduction/
- ReAct Pattern: https://arxiv.org/abs/2210.03629
"""

import asyncio
import sys

from langchain_core.tools.structured import StructuredTool
from langchain_openai import ChatOpenAI
from langfuse._client.client import Langfuse

# LangFuse integration for AI agent tracing and monitoring
# Provides comprehensive observability for LangChain/LangGraph applications
# See: https://langfuse.com/integrations/frameworks/langchain
from langfuse.langchain import CallbackHandler
from langgraph.prebuilt import create_react_agent

# Add current directory to sys.path for local imports
sys.path.insert(0, ".")

from core.logging import setup_logger
from core.settings import settings


async def sum_two_integers(a: int, b: int) -> int:
    """
    Sum up two integers.

    Args:
        a (int): The first integer.
        b (int): The second integer.

    Returns:
        int: The sum of the two integers.
    """
    return a + b


async def main():
    """
    Main asynchronous function.

    Sets up LangFuse tracing, initializes the LLM, creates a ReAct agent with tools,
    and streams events for a user query.
    """
    # Initialize LangFuse client for tracing
    Langfuse(
        public_key=settings.langfuse.public_key,
        secret_key=settings.langfuse.secret_key,
        host=settings.langfuse.base_url,
        tracing_enabled=settings.langfuse.enabled,
    )
    # Set up LangFuse CallbackHandler for LangChain tracing
    langfuse_handler = CallbackHandler(public_key=settings.langfuse.public_key)
    # Set up logger
    logger = await setup_logger(__name__)

    # Initialize the language model (using YandexGPT via OpenAI interface)
    llm = ChatOpenAI(
        api_key=settings.yandex_gpt.api_key,
        base_url=settings.yandex_gpt.base_url,
        model_name=settings.yandex_gpt.model_name,
    )
    # Define tools for the agent
    tools = [
        StructuredTool.from_function(
            name=sum_two_integers.__name__,
            description=sum_two_integers.__doc__,
            coroutine=sum_two_integers,
        )
    ]

    # Create the ReAct agent graph
    graph = create_react_agent(
        model=llm,
        tools=tools,
    )

    # Stream events from the agent for the user query
    async for event in graph.astream(
        {"messages": [{"role": "user", "content": "What's 10+2?"}]},
        {"callbacks": [langfuse_handler]},
        stream_mode="values",
    ):
        # Log each event
        await logger.info(f"Event: {event}")

    # Shut down the logger
    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
