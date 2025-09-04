"""
LangGraph with PostgreSQL Checkpointer Example

This script demonstrates LangGraph's memory persistence capabilities using PostgreSQL
as the checkpointer backend. It showcases how to build a conversational agent that
maintains memory across interactions, integrated with LangFuse for tracing and monitoring.

The script performs the following:
1. Sets up LangFuse for AI agent tracing and monitoring
2. Initializes YandexGPT as the language model via OpenAI interface
3. Creates a ReAct agent with a simple math tool
4. Configures PostgreSQL checkpointer for memory persistence
5. Demonstrates memory retention across multiple conversation turns

Key Features Demonstrated:
- ✅ LangGraph memory persistence with PostgreSQL
- ✅ LangFuse integration for tracing and monitoring
- ✅ YandexGPT integration via OpenAI-compatible interface
- ✅ Async operations with proper connection pooling
- ✅ Tool usage in conversational agents
- ✅ Thread-based conversation memory

Prerequisites:
- PostgreSQL database running (configured in settings)
- Yandex Cloud account with foundation models access
- LangFuse instance running (optional, for tracing)
- Environment variables configured in settings

Usage:
    cd backend
    uv run python scripts/langgraph_with_checkpointer_example.py

Expected output:
    INFO messages showing agent events and memory retention
    LangFuse traces (if enabled) showing agent execution flow

Technical Details:
- Uses shared PostgreSQL container with multiple databases
- Implements async connection pooling for optimal performance
- Demonstrates thread-based memory isolation
- Shows proper cleanup and resource management
"""

import sys
import asyncio

# LangFuse integration for AI agent tracing and monitoring
# See: https://langfuse.com/integrations/frameworks/langchain
# And: https://langfuse.com/guides/cookbook/example_langgraph_agents
from langfuse.langchain import CallbackHandler
from langchain_openai import ChatOpenAI
from langchain_core.tools.structured import StructuredTool
from langgraph.prebuilt import create_react_agent
from langfuse._client.client import Langfuse
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver, AsyncConnectionPool

# Add current directory to sys.path for local imports
sys.path.insert(0, ".")

from core.settings import settings
from core.logging import setup_logger


async def sum_two_integers(a: int, b: int) -> int:
    """
    Sum up two integers and return the result.

    This is a simple demonstration tool that showcases how LangGraph agents
    can use external functions to perform calculations and provide answers.

    Args:
        a (int): The first integer to add
        b (int): The second integer to add

    Returns:
        int: The arithmetic sum of the two input integers

    Example:
        >>> await sum_two_integers(5, 3)
        8
    """
    return a + b


async def main():
    """
    Main asynchronous function demonstrating LangGraph with PostgreSQL checkpointer.

    This function sets up a complete conversational AI agent with the following components:
    1. LangFuse tracing for monitoring agent behavior
    2. YandexGPT as the language model
    3. A simple math tool for demonstration
    4. PostgreSQL-based memory persistence
    5. Multi-turn conversation with memory retention

    The example shows how the agent can remember previous interactions
    within the same conversation thread, demonstrating persistent memory.
    """
    # Initialize structured logging
    logger = await setup_logger(__name__)

    # Phase 1: Initialize LangFuse for tracing and monitoring
    # LangFuse provides observability into AI agent behavior and performance
    await logger.info("Initializing LangFuse client for tracing...")
    Langfuse(
        public_key=settings.langfuse.public_key,
        secret_key=settings.langfuse.secret_key,
        host=settings.langfuse.base_url,
        tracing_enabled=settings.langfuse.enabled,
    )

    # Set up LangFuse callback handler for LangChain/LangGraph tracing
    langfuse_handler = CallbackHandler(public_key=settings.langfuse.public_key)

    # Phase 2: Initialize the language model
    # Using YandexGPT through OpenAI-compatible interface for better tool support
    await logger.info("Initializing YandexGPT language model...")
    llm = ChatOpenAI(
        api_key=settings.yandex_gpt.api_key,
        base_url=settings.yandex_gpt.base_url,
        model_name=settings.yandex_gpt.model_name,
    )

    # Phase 3: Define tools for the agent
    # Tools allow the agent to perform specific actions beyond just conversation
    await logger.info("Setting up agent tools...")
    tools = [
        StructuredTool.from_function(
            name=sum_two_integers.__name__,
            description=sum_two_integers.__doc__,
            coroutine=sum_two_integers,  # Use coroutine for async execution
        )
    ]

    # Phase 4: Set up PostgreSQL checkpointer for memory persistence
    # This enables the agent to maintain conversation history across interactions
    # Uses a shared PostgreSQL container hosting multiple databases
    await logger.info("Setting up PostgreSQL checkpointer for memory persistence...")
    connection_kwargs = {"autocommit": True}  # Enable autocommit for better performance

    async with AsyncConnectionPool(
        conninfo=settings.langgraph_checkpointer.postgres_connection_string,
        kwargs=connection_kwargs,
    ) as pool:
        # Create the checkpointer instance
        checkpointer = AsyncPostgresSaver(pool)

        # Ensure database tables exist (idempotent operation)
        await checkpointer.setup()
        await logger.info("PostgreSQL checkpointer initialized successfully")

        # Phase 5: Create the ReAct agent graph with memory persistence
        # ReAct (Reasoning + Acting) agents can use tools to accomplish tasks
        await logger.info("Creating ReAct agent with memory persistence...")
        graph = create_react_agent(
            model=llm,
            tools=tools,
            checkpointer=checkpointer,  # Enables memory across interactions
        )

        # Phase 6: First interaction - Demonstrate tool usage
        await logger.info("Starting first conversation turn...")
        async for event in graph.astream(
            {"messages": [{"role": "user", "content": "What's 10+2?"}]},
            {
                "configurable": {"thread_id": "0"},  # Thread ID for memory isolation
                "callbacks": [langfuse_handler],  # Enable LangFuse tracing
            },
            stream_mode="values",  # Stream intermediate values
        ):
            # Log each event to show agent reasoning and tool usage
            await logger.info(f"Event: {event}")

        # Phase 7: Second interaction - Demonstrate memory retention
        # The agent should remember the previous question and answer
        await logger.info("Starting second conversation turn to test memory...")
        async for event in graph.astream(
            {"messages": [{"role": "user", "content": "What did I ask before?"}]},
            {
                "configurable": {
                    "thread_id": "0"
                },  # Same thread ID to access previous memory
                "callbacks": [langfuse_handler],
            },
            stream_mode="values",
        ):
            # Log events to demonstrate memory working
            await logger.info(f"Memory test event: {event}")

        await logger.info("Conversation completed successfully with memory retention")

    # Phase 8: Clean shutdown
    await logger.shutdown()


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
