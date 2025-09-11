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

sys.path.append(".")

from data.pydantic.models.user.cv.cv import UserCV
from ai.llm import llm
from ai.agentic.cv_builder import user_cv_builder


# ========= State =========


class OnboardingState(AgentState):
    """State for Onboarding workflow."""
    user_id: str
    cv: Optional[UserCV]
    

# ======== Tools ========


user_cv_builder = user_cv_builder.compile()


async def call_cv_builder(state: Annotated[dict, InjectedState], tool_call_id: Annotated[str, InjectedToolCallId]) -> bool:
    """Call the CV Builder workflow to extract structured CV data."""
    
    result = user_cv_builder.ainvoke(
        {
            "text": str(state["messages"]),
            "iterations_left": 3
        },
    )
    
    return Command(
        update={
            "cv": result["cv"],
            "messages": [ToolMessage("Extracted cv from messages", tool_call_id=tool_call_id)],
        }
    )


async def finalize_onboarding(state: Annotated[dict, InjectedState], tool_call_id: Annotated[str, InjectedToolCallId]) -> Command:
    """Finalize onboarding by ensuring CV is present."""
    return Command(
        update={
            "goto": END,
            "messages": [ToolMessage("Finalized onboarding", tool_call_id=tool_call_id)],
        }
    )


onboarding_tools = [
    StructuredTool(
        name="call_cv_builder",
        description="Используйте этот инструмент для передачи сообщений в рабочий процесс CV Builder и сохранения извлеченного CV.",
        coroutine=call_cv_builder,
        args_schema={}
    ),
    StructuredTool(
        name="finalize_onboarding",
        description="Используйте этот инструмент для завершения процесса онбординга после сбора всей информации.",
        coroutine=finalize_onboarding,
        args_schema={}
    ),
]


# ======= Nodes =======


onboarding_prompt_template = ChatPromptTemplate.from_messages(
    [
        SystemMessagePromptTemplate.from_template(
            """
Ты - агент, который задает пользователю вопросы для заполнения его профиля.
Твоя задача - задавать вопросы, получать ответы и формировать профиль пользователя.

Ты супервайзер агента по обновлению профиля пользователя: вызывай его только когда получил значительную новую информацию для обновления профиля, такую как новые навыки, опыт работы или образование. Не вызывай обновление после каждого ответа пользователя, чтобы избежать ненужных циклов.

После вызова обновления профиля, продолжай задавать вопросы по оставшимся пунктам профиля, не повторяя уже заданные вопросы.

Текущий профиль пользователя:
{cv}
"""
        ),
        MessagesPlaceholder("messages"),
    ]
)

# Use in app.state
# onboarding = create_react_agent(
#     llm=llm,
#     tools=onboarding_tools,
#     prompt_template=onboarding_prompt_template,
#     state_schema=OnboardingState,
# )
