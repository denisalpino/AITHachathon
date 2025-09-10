from langgraph.prebuilt.chat_agent_executor import create_react_agent, AgentState


class StartQuestionnaireState(AgentState):
    """
    LangGraph State

    Attributes:
        messages: History of messages in the conversation.
    """

    user_profile: dict = {}
    user_id: str = ""
