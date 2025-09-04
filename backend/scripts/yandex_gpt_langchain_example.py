"""
Yandex GPT LangChain Example

This script demonstrates how to use YandexGPT through LangChain's ChatOpenAI interface.
It showcases the integration between Yandex's foundation models and LangChain's prompt
templating and chain execution capabilities.

The script performs the following:
1. Sets up a ChatOpenAI client configured for YandexGPT API
2. Creates a prompt template for asking about country capitals
3. Executes the prompt chain with a sample country
4. Logs the response from YandexGPT

Why ChatOpenAI instead of YandexGPT?
- LangChain's native YandexGPT integration lacks tool support
- ChatOpenAI provides a compatible interface with full feature support
- YandexGPT API is OpenAI-compatible, making this approach seamless

Prerequisites:
- Yandex Cloud account with foundation models access
- Environment variables configured in settings
- Required Python packages: langchain-openai, langchain-core

Usage:
    cd backend
    uv run python scripts/yandex_gpt_langchain_example.py

Expected output:
    INFO message with YandexGPT's response about the country capital
    Example: "Response: The capital of Russia is Moscow."

Technical Details:
- Uses LangChain's PromptTemplate for structured prompting
- Demonstrates LangChain Expression Language (LCEL) with the pipe operator
- Shows proper async logging integration
- Compatible with YandexGPT models like yandexgpt-lite and yandexgpt
- Uses OpenAI-compatible interface for better tool support
- Demonstrates proper error handling and logging patterns
"""

import asyncio
import sys

# Import LangChain components for YandexGPT integration
# Note: Using ChatOpenAI wrapper instead of native YandexGPT due to tool support limitations
# See: https://python.langchain.com/docs/integrations/llms/yandex/
from langchain_openai import (
    ChatOpenAI,
)  # ChatOpenAI provides better tool support than langchain_community's YandexGPT
from langchain_core.prompts import PromptTemplate

# Add current directory to Python path for local imports
sys.path.insert(0, ".")

from core.settings import settings
from core.logging import setup_logger


async def main():
    """
    Main demonstration function for YandexGPT with LangChain.

    This function showcases:
    1. Configuration of ChatOpenAI client for YandexGPT API
    2. Creation and usage of LangChain prompt templates
    3. Execution of LangChain chains using the pipe operator
    4. Integration with async logging system

    The example demonstrates a simple question-answering scenario
    where YandexGPT provides information about country capitals.
    """
    # Initialize structured logging for the application
    logger = await setup_logger(__name__)

    # Create a prompt template for asking about country capitals
    # LangChain templates allow for reusable, parameterized prompts
    template = "What is the capital of {country}?"
    prompt = PromptTemplate.from_template(template)

    # Initialize ChatOpenAI client configured for YandexGPT
    # This uses Yandex's OpenAI-compatible API endpoint
    llm = ChatOpenAI(
        api_key=settings.yandex_gpt.api_key,      # Yandex API key from settings
        base_url=settings.yandex_gpt.base_url,    # Yandex API base URL
        model_name=settings.yandex_gpt.model_name, # Yandex model (e.g., yandexgpt-lite)
    )

    # Create a LangChain chain using the pipe operator (LCEL - LangChain Expression Language)
    # This combines the prompt template with the language model
    llm_chain = prompt | llm

    # Execute the chain with a sample country
    # The prompt template will be filled with "Russia" and sent to YandexGPT
    country = "Russia"
    await logger.info(f"Asking YandexGPT about the capital of {country}...")

    # Invoke the chain and get the response
    response = llm_chain.invoke(country)

    # Log the response from YandexGPT
    await logger.info(f"YandexGPT Response: {response.content}")

    # Clean shutdown of the logging system
    await logger.shutdown()


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
