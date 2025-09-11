import sys
from typing import TypedDict, Dict, Any, Optional, Annotated

from pydantic import BaseModel
from langgraph.graph import END, START, StateGraph
from langchain_core.runnables import Runnable
from langchain.prompts import SystemMessagePromptTemplate, ChatPromptTemplate, MessagesPlaceholder
from trustcall import create_extractor
from langgraph.types import Command
from langchain.tools import StructuredTool
from langchain_core.tools import tool, InjectedToolCallId
from langchain_core.messages import ToolMessage
from langgraph.prebuilt import InjectedState, create_react_agent
from langgraph.prebuilt.chat_agent_executor import AgentState
from langchain_core.tools import tool

sys.path.append(".")

from data.models.user.cv.cv import UserCV
from ai.llm import llm
from ai.agentic.cv_builder import extract_user_cv_from_context, update_user_cv_from_context

# Global users storage - will be set from app.py
users_storage = None

def set_users_storage(users_dict):
    global users_storage
    users_storage = users_dict


# ========= State =========


class OnboardingState(AgentState):
    """State for Onboarding workflow."""
    user_id: str
    cv: Optional[UserCV]
    cv_text: Optional[str]
    missing_fields: str
    required_missing_fields: str
    

# ======== Tools ========


@tool
async def call_cv_builder(patch_request: str, state: Annotated[dict, InjectedState], tool_call_id: Annotated[str, InjectedToolCallId]) -> Command:
    """
    Используйте этот инструмент для передачи сообщений в рабочий процесс CV Builder и сохранения извлеченного CV.
    
    Если после вызова нужно поле не было обновлено, вызовите его снова с более подробным запросом.
    """

    context = f"Требуемые правки: <patch_request>{patch_request.split(".")}</patch_request>\n\nДиалог пользователя с рекрутером:\n{state['messages']}"
    existing_cv = state.get("cv")
    user_id = state.get("user_id")

    if existing_cv and isinstance(existing_cv, dict):
        # Convert dict back to UserCV object
        cv_obj = UserCV(**existing_cv)
        cv = await update_user_cv_from_context(cv_obj, context)
    elif existing_cv and isinstance(existing_cv, UserCV):
        cv = await update_user_cv_from_context(existing_cv, context)
    else:
        cv = await extract_user_cv_from_context(context)

    print(cv.drivers.goal)

    # Update the global users storage if available
    if users_storage is not None and user_id:
        if user_id in users_storage:
            users_storage[user_id].cv = cv

    return Command(
        update={
            "cv": cv,
            "cv_text": cv.model_dump_json(indent=2),
            "messages": [ToolMessage("Extracted cv from messages", tool_call_id=tool_call_id)],
        }
    )

onboarding_tools = [
    call_cv_builder,
]


# ======= Nodes =======


onboarding_prompt_template = ChatPromptTemplate.from_messages(
    [
        SystemMessagePromptTemplate.from_template(
            """
Ты - агент, который задает пользователю вопросы для заполнения его профиля.
Твоя задача - задавать вопросы, получать ответы и формировать профиль пользователя.

Ты супервайзер агента по обновлению профиля пользователя: вызывай его только когда получил значительную новую информацию для обновления профиля, такую как новые навыки, опыт работы или образование. Не вызывай обновление после каждого ответа пользователя, чтобы избежать ненужных циклов.

После вызова обновления профиля, продолжай задавать вопросы по оставшимся пунктам профиля. Если после вызова нужно поле не было обновлено, вызовите его снова с более подробным запросом.

Пропущенные поля (требуют заполнения):
{missing_fields}

Требуемые пропущенные поля (обязательно заполнить):
{required_missing_fields}
"""
        ),
        MessagesPlaceholder("messages"),
    ]
)
