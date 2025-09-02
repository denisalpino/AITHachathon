import sys

from langchain_community.llms import YandexGPT  # https://python.langchain.com/docs/integrations/llms/yandex/
from langchain_core.prompts import PromptTemplate

sys.path.insert(0, ".")

from core.settings import settings
from core.logging import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)

template = "What is the capital of {country}?"
prompt = PromptTemplate.from_template(template)

llm = YandexGPT(
    api_key=settings.yandex_gpt.api_key,
    folder_id=settings.yandex_gpt.folder_id,
    model_name=settings.yandex_gpt.model_name
)
llm_chain = prompt | llm

country = "Russia"
response = llm_chain.invoke(country)
logger.info(f"Response: {response}")
