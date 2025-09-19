# survey_graph.py
from typing import Annotated, TypedDict, List, Literal

from pydantic import ValidationError
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage

# from your_project.models import DraftUserProfile
# from your_project.agents import InterviewerAgent, ExtractorAgent
# from your_project.mcp_tools import ProfileToolsClient  # Клиент для MCP-сервера


class SurveyState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]          # messages from dialogue
    draft_profile: DraftUserProfile                               # current draft profile
    session_id: str                                               # session ID for checkpointing
    next: Literal["interview", "extract", "validate", "finalize"] # The next action


def create_survey_graph(
    interviewer_agent: InterviewerAgent,
    extractor_agent: ExtractorAgent,
    mcp_tools_client: ProfileToolsClient,
    checkpointer: AsyncPostgresSaver
):
    builder = StateGraph(SurveyState, context_schema=SurveyConfig)

    async def interview_node(state: SurveyState):
        """Узел интервьюера: решает, какой вопрос задать."""
        # Агент интервьюера анализирует текущий профиль и историю сообщений
        # и решает, какой вопрос задать дальше или завершить.
        decision = await interviewer_agent.ainvoke(
            state["messages"],
            {"draft_profile": state["draft_profile"].model_dump_json()}
        )
        new_message = AIMessage(content=decision.question)

        return {
            "messages": [new_message],
            "next": "extract" if not decision.completed else "finalize"
        }

    async def extract_node(state: SurveyState):
        """Узел экстрактора: извлекает данные из ответа пользователя."""
        # Collact last answer from user
        last_human_message = state["messages"][-1]
        # Collact last question from interviewer
        last_question = state["messages"][-2]

        if not isinstance(last_human_message, HumanMessage):
            raise ValueError("Last message is not from human")

        # Агент-экстрактор генерирует JSON Patch на основе ответа
        patch_ops = await extractor_agent.ainvoke({
            "user_input": last_human_message.content,
            "question": last_question.content,
            "draft_profile": state["draft_profile"].model_dump(),
        })

        # ИСПОЛЬЗУЕМ MCP-ИНСТРУМЕНТ для применения патча
        updated_profile_dump = await mcp_tools_client.apply_json_patch(
            state["draft_profile"].model_dump(),
            patch_ops
        )

        updated_profile = DraftUserProfile(**updated_profile_dump)
        return {"draft_profile": updated_profile, "next": "validate"}

    async def validate_node(state: SurveyState):
        """Узел валидации: проверяет прогресс и решает, что делать дальше."""
        # ИСПОЛЬЗУЕМ MCP-ИНСТРУМЕНТ для анализа профиля
        suggestions = await mcp_tools_client.suggest_fields_to_fill(
            state["draft_profile"].model_dump()
        )

        if not suggestions:
            # Все важные поля заполнены, можно завершать
            return {"next": "finalize"}
        else:
            # Есть что спросить, возвращаемся к интервьюеру
            return {"next": "interview"}

    async def finalize_node(state: SurveyState):
        """Узел финализации: конвертирует Draft в финальный профиль."""
        try:
            final_profile = state["draft_profile"].to_final()
            # Сохраняем финальный профиль в БД, отправляем куда-то ещё...
            # await profile_service.save(final_profile)
            return {"final_profile": final_profile, "next": END}
        except ValidationError as e:
            # Если финализация не удалась, возвращаем на валидацию
            return {"next": "validate"}

    # Constructing graph
    builder.add_node("interview", interview_node)
    builder.add_node("extract", extract_node)
    builder.add_node("validate", validate_node)
    builder.add_node("finalize", finalize_node)

    # --- Определяем поток ---
    builder.set_entry_point("interview")

    builder.add_edge("interview", "extract")
    builder.add_edge("extract", "validate")
    builder.add_conditional_edges(
        "validate",
        # Решаем, продолжать интервью или завершать
        lambda state: state["next"],
        {
            "interview": "interview",
            "finalize": "finalize",
        }
    )
    builder.add_edge("finalize", END)

    # Компилируем граф с чекпоинтером
    return builder.compile(checkpointer=checkpointer)