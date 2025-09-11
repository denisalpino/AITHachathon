import sys
from typing import TypedDict, Dict, Any, Optional, Annotated

from pydantic import BaseModel
from langgraph.graph import END, START, StateGraph
from langchain_core.runnables import Runnable
from langchain.prompts import SystemMessagePromptTemplate, ChatPromptTemplate, MessagesPlaceholder
from trustcall import create_extractor
from langgraph.types import Command
from langchain.tools import StructuredTool
from langgraph.prebuilt import InjectedState

sys.path.append(".")

from data.pydantic.models.user.cv.cv import UserCV
from ai.llm import llm


# ========= State =========


class OnboardingState(TypedDict):
    """State for Onboarding workflow."""
    messages: list[Dict[str, Any]]
    user_id: str
    cv: Optional[UserCV]
    iterations_left: int = 3
    

# ======== Tools ========


async def call_cv_builder(state: Annotated[dict, InjectedState]) -> Optional[UserCV]:
    """Call the CV Builder workflow to extract structured CV data."""
    return Command(
        goto="cv_builder",
        graph=Command.PARENT,
        update={"iterations_left": state.get("iterations_left", 0) - 1},
    )


async def finalize_onboarding(state: Annotated[dict, InjectedState]) -> OnboardingState:
    """Finalize onboarding by ensuring CV is present."""
    if state.get("cv") is None:
        raise ValueError("No CV provided.")
    return state


onboarding_tools = [
    StructuredTool(
        name="call_cv_builder",
        description="Use this tool to pass messages to the CV Builder workflow and save the extracted CV.",
        coroutine=call_cv_builder,
    ),
    StructuredTool(
        name="finalize_onboarding",
        description="Use this tool to finalize the onboarding process once all information is collected.",
        coroutine=finalize_onboarding,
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

async def onboarding_node(state: OnboardingState) -> OnboardingState:
    return await llm.ainvoke(
        onboarding_prompt_template.format_prompt(
            cv=state.get("cv").model_dump_json(indent=2) if state.get("cv") else "Профиль пуст"
        ).to_messages()
    ).model_dump()


# ===== Edges =====


async def onboarding_edge(state: OnboardingState) -> str:
    if state.get("iterations_left", 0) <= 0:
        return END
    if state.get("cv") is None:
        return "call_cv_builder"
    return "onboarding"


# ======== Onboarding Workflow ========


onboarding = StateGraph(state_schema=OnboardingState)
