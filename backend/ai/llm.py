import sys
import asyncio

from langchain_openai import ChatOpenAI

sys.path.insert(0, "..")

from core.logging import setup_logger
from core.settings import settings

# Set up the base language model (YandexGPT)
llm = ChatOpenAI(
    api_key=settings.yandex_gpt.api_key,
    base_url=settings.yandex_gpt.base_url,
    model_name=settings.yandex_gpt.model_name,
)
