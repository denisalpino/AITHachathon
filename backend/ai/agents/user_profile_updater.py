from langgraph.prebuilt.chat_agent_executor import create_react_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, SystemMessagePromptTemplate
from langchain_core.tools.structured import StructuredTool

from ai.state.start_questionnaire_state import StartQuestionnaireState
from ai.llm import llm
from models.user_profile import UserProfile


async def update_user_profile(user_profile: UserProfile) -> bool:
    # TODO: Implement the logic to update the user profile in the database
    return True

user_profile_updater_agent_prompt_template = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(
"""
Ты - агент по обновлению профиля пользователя на основе его ответов на вопросы.
Твоя задача - использовать доступные инструменты и обновить профиль пользователя на основе его ответов.

Текущий профиль пользователя:
{user_profile}
"""
    ),
    MessagesPlaceholder("messages"),
])


user_profile_updater_agent_tools = [
    StructuredTool.from_function(
        name=update_user_profile.__name__,
        description="Обновляет профиль пользователя на основе предоставленных данных. Принимает объект UserProfile и возвращает True, если обновление прошло успешно, иначе False.",
        coroutine=update_user_profile,
        args_schema=UserProfile,
    )
]


user_profile_updater_agent = create_react_agent(
    name="user_profile_updater_agent",
    model=llm,
    tools=user_profile_updater_agent_tools,
    prompt=user_profile_updater_agent_prompt_template,
    state_schema=StartQuestionnaireState,
)
