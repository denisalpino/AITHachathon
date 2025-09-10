from typing import Optional
from pydantic import BaseModel
from ai.agents.base import BaseAgent
from langchain_openai import ChatOpenAI

class ProfileExtractor:
    def __init__(self):
        self.agent: BaseAgent

    async def initialize(self):
        """Инициализация агента-экстрактора"""
        self.agent = await BaseAgent.create(
            agent_name="extractor",
            llm_wrapper=ChatOpenAI,
            mode="completion",
            output_type="pydantic",
            schema=UserProfile,
            schema_extraction="native"
        )

    async def extract_from_response(
        self,
        user_input: str,
        current_profile: UserProfile,
        current_question: Optional[str] = None
    ) -> UserProfile:
        """
        Извлечение информации из ответа пользователя и обновление профиля
        """
        placeholders = {
            "user_input": user_input,
            "current_profile": current_profile.model_dump_json(),
            "current_question": current_question or "Общая информация"
        }

        # Вызов агента для извлечения данных
        extracted_data = await self.agent.ainvoke(placeholders)

        # Слияние обновлений с текущим профилем
        return self.merge_profiles(current_profile, extracted_data)

    def merge_profiles(self, old_profile: UserProfile, new_data: UserProfile) -> UserProfile:
        """
        Умное слияние профилей с сохранением существующих данных
        """
        old_dict = old_profile.model_dump()
        new_dict = new_data.model_dump(exclude_unset=True)

        merged_dict = {}

        for field in old_dict.keys():
            old_value = old_dict[field]
            new_value = new_dict.get(field)

            if new_value is None:
                # Поле не обновлялось
                merged_dict[field] = old_value
            elif isinstance(old_value, list) and isinstance(new_value, list):
                # Для списков объединяем элементы
                merged_dict[field] = old_value + new_value
            else:
                # Для скалярных значений заменяем
                merged_dict[field] = new_value

        return UserProfile(**merged_dict)