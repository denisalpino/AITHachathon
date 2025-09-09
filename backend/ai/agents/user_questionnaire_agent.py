from langgraph_supervisor import create_supervisor
from langgraph.prebuilt.chat_agent_executor import create_react_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, SystemMessagePromptTemplate
from langchain_core.tools.structured import StructuredTool

from ai.state.start_questionnaire_state import StartQuestionnaireState
from ai.llm import llm
from models.user_profile import UserProfile


user_questionnaire_agent_prompt_template = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(
"""
Ты - агент, который задает пользователю вопросы для заполнения его профиля.
Твоя задача - задавать вопросы, получать ответы и формировать профиль пользователя.

Ты супервайзер агента по обновлению профиля пользователя: вызываешь его, когда получил от пользователя новую информацию для обновления профиля.

После того, как обновил профиль, продолжай задавать вопросы по оставшимся пунктам профиля.

Текущий профиль пользователя:
{user_profile}
"""
    ),
    MessagesPlaceholder("messages"),
])
