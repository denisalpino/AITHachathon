from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langfuse.langchain import CallbackHandler
from ai.agents.base import BaseAgent
from langchain_openai import ChatOpenAI


class SurveyGraph:
    def __init__(self):
        self.graph = None
        self.checkpointer = None

    async def initialize(self):
        # Инициализация агентов
        self.interviewer = await BaseAgent.create(
            agent_name="interviewer",
            llm_wrapper=ChatOpenAI,
            mode="chat",
            output_type="pydantic",
            schema=InterviewerDecision,
            schema_extraction="native"
        )

        self.extractor = await BaseAgent.create(
            agent_name="extractor",
            llm_wrapper=ChatOpenAI,
            mode="completion",
            output_type="pydantic",
            schema=UserProfile,
            schema_extraction="native"
        )

        # Настройка чекпоинтера
        self.checkpointer = AsyncPostgresSaver(
            conninfo=settings.langgraph_checkpointer.postgres_connection_string
        )

        # Построение графа
        builder = StateGraph(GraphState)
        builder.add_node("interview", self.interview_node)
        builder.add_node("extract", self.extract_node)
        builder.add_conditional_edges("interview", self.decide_next_after_interview)
        builder.add_conditional_edges("extract", self.decide_next_after_extract)
        builder.set_entry_point("interview")

        self.graph = builder.compile(checkpointer=self.checkpointer)

    async def interview_node(self, state: GraphState):
        # Вызов интервьюера
        decision = await self.interviewer.ainvoke(
            state["messages"],
            placeholders={"profile": state["profile"].model_dump_json()}
        )

        return {
            "messages": [AIMessage(content=decision.question)],
            "current_question": decision.question,
            "next": "extract" if not decision.completed else "end"
        }

    async def extract_node(self, state: GraphState):
        # Извлечение информации из последнего сообщения
        last_message = state["messages"][-1].content

        updated_profile = await self.extractor.ainvoke({
            "message": last_message,
            "current_profile": state["profile"].model_dump_json(),
            "current_question": state["current_question"]
        })

        # Мердж профилей
        merged_profile = self.merge_profiles(state["profile"], updated_profile)

        return {"profile": merged_profile, "next": "interview"}

    def merge_profiles(self, old: UserProfile, new: UserProfile) -> UserProfile:
        # Реализация мерджа профилей
        merged_dict = old.model_dump()
        new_dict = new.model_dump(exclude_unset=True)

        for key, value in new_dict.items():
            if isinstance(value, list):
                merged_dict[key] = merged_dict[key] + value
            elif value is not None:
                merged_dict[key] = value

        return UserProfile(**merged_dict)

    def decide_next_after_interview(self, state: GraphState):
        return state["next"]

    def decide_next_after_extract(self, state: GraphState):
        return state["next"]

# Инициализация графа
survey_graph = SurveyGraph()
await survey_graph.initialize()