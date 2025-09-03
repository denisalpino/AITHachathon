import asyncio
import sys

# from langchain_community.llms import YandexGPT  # https://python.langchain.com/docs/integrations/llms/yandex/
from langchain_openai import (
    ChatOpenAI,
)  # We are using ChatOpenAI wrapper over YandexGPT openai-like api because langchain_community's version has no tools support
from langchain_core.prompts import PromptTemplate

sys.path.insert(0, ".")

from core.settings import settings
from core.logging import setup_logger


async def main():
    logger = await setup_logger(__name__)

    template = "What is the capital of {country}?"
    prompt = PromptTemplate.from_template(template)

    llm = ChatOpenAI(
        api_key=settings.yandex_gpt.api_key,
        base_url=settings.yandex_gpt.base_url,
        model_name=settings.yandex_gpt.model_name,
    )
    llm_chain = prompt | llm

    country = "Russia"
    response = llm_chain.invoke(country)
    await logger.info(f"Response: {response}")

    await logger.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
