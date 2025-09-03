import sys
import asyncio

# Integration with LangFuse for tracing and monitoring
# See: https://langfuse.com/integrations/frameworks/langchain
# And: https://langfuse.com/guides/cookbook/example_langgraph_agents
from langfuse.langchain import CallbackHandler
from langgraph.graph import MessagesState
from langchain_openai import ChatOpenAI
from langchain_core.tools.structured import StructuredTool
from langgraph.prebuilt import create_react_agent
from langfuse._client.client import Langfuse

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
    create a ReAct agent with tools, and stream events for a user query.
    """
    # Initialize LangFuse client for tracing
    langfuse = Langfuse(
        public_key=settings.langfuse.public_key,
        secret_key=settings.langfuse.secret_key,
        host=settings.langfuse.host,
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
            stream_mode="values"
        ):
        # Log each event
        await logger.info(f"Event: {event}")

    # Shut down the logger
    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
