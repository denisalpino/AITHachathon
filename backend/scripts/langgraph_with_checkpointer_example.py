import sys
import asyncio

# Integration with LangFuse for tracing and monitoring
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
    Main asynchronous function to set up LangFuse tracing, initialize the LLM,
    create a ReAct agent with tools, configure LangGraph checkpointer for memory persistence,
    and stream events for user queries.

    This example demonstrates LangGraph's memory capabilities using PostgreSQL as the
    checkpointer backend. The setup uses a single PostgreSQL container that hosts
    multiple databases, including one for LangGraph checkpointer and others for
    related services like LangFuse.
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

    # Set up LangGraph checkpointer for memory persistence using PostgreSQL
    # This uses a single PostgreSQL container that hosts multiple databases,
    # including the LangGraph checkpointer database and others for services like LangFuse
    connection_kwargs = {"autocommit": True}
    async with AsyncConnectionPool(
        conninfo=settings.langgraph_checkpointer.postgres_connection_string,
        kwargs=connection_kwargs,
    ) as pool:
        checkpointer = AsyncPostgresSaver(pool)
        await checkpointer.setup() # Create necessary tables if they don't exist
        # Create the ReAct agent graph with memory persistence
        graph = create_react_agent(
            model=llm,
            tools=tools,
            checkpointer=checkpointer,
        )

        # First interaction: Ask a simple math question to demonstrate tool usage
        async for event in graph.astream(
            {"messages": [{"role": "user", "content": "What's 10+2?"}]},
            {"configurable": {"thread_id": "0"}, "callbacks": [langfuse_handler]},
            stream_mode="values",
        ):
            # Log each event
            await logger.info(f"Event: {event}")

        # Second interaction: Ask about previous query to demonstrate memory retention
        # The agent should remember the previous question and answer due to checkpointer
        async for event in graph.astream(
            {"messages": [{"role": "user", "content": "What I asked before?"}]},
            {"configurable": {"thread_id": "0"}, "callbacks": [langfuse_handler]},
            stream_mode="values",
        ):
            # Log each event
            await logger.info(f"Event: {event}")

        # Shut down the logger
        await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
