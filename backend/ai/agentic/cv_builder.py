import sys
from typing import TypedDict, Dict, Any, Union, Optional

from pydantic import BaseModel
from langgraph.graph import END, START, StateGraph
from langchain_core.runnables import Runnable
from langchain.prompts import PromptTemplate
from trustcall import create_extractor

sys.path.append(".")

from data.pydantic.models.user.cv.cv import UserCV
from ai.llm import llm


# ======== State ========


class CVBuilderState(TypedDict):
    """State for CV Builder workflow."""
    text: str
    cv: Optional[UserCV]
    is_valid: Optional[bool]
    validator_feedback: Optional[str]
    iterations_left: int


# ======== CV Extractor ========


cv_extractor: Runnable = create_extractor(
    llm=llm,
    tools=[UserCV],
    tool_choice="UserCV",
)


cv_extractor_initial_prompt = PromptTemplate(
    input_variables=["text"],
    template=(
"""
Извлеки структурированные данные из следующего текста:
<text>
{text}
</text>
"""
    ),
)


cv_extractor_feedback_prompt = PromptTemplate(
    input_variables=["text", "validator_feedback"],
    template=(
"""
Извлеки структурированные данные из следующего текста:
<text>
{text}
</text>

Учти пожелания:
<validator_feedback>
{validator_feedback}
</validator_feedback>
"""
    ),
)


async def cv_extractor_node(state: CVBuilderState) -> Dict[str, Any]:
    """
    Extract CV model from text using AI.

    Args:
        state: Current workflow state.

    Returns:
        Updated state with extracted model.
    """
    # Extract text and feedback from state
    text = state["text"]
    validator_feedback = state.get("validator_feedback")

    # Choose prompt based on presence of feedback
    if validator_feedback is None:
        prompt = cv_extractor_initial_prompt.format(text=text)
    else:
        prompt = cv_extractor_feedback_prompt.format(text=text, validator_feedback=validator_feedback)

    # Invoke the extractor
    if state.get("cv") is None:
        result = await cv_extractor.ainvoke(prompt)
    else:
        result = await cv_extractor.ainvoke({
            "messages": [{"role": "user", "content": prompt}],
            "existing": {"UserCV": state.get("cv")}
        })

    # Update state
    cv = state.get("cv")
    responses = result.get("responses", [])

    # If we got a new response, update the cv
    if responses:
        cv = responses[0]
    return {
        "cv": cv,
        "iterations_left": state["iterations_left"] - 1,
    }


# ======== CV Validator ========


class CVValidatorOutput(BaseModel):
    is_valid: bool
    feedback: str


cv_validator_prompt = PromptTemplate(
    input_variables=["text", "cv_model_json"],
    template=(
"""
Проверьте полноту, точность и соответствие между текстом и моделью:

<cv>
{text}
</cv>

<model>
{cv_model_json}
</model>

Ответь JSON объектом, содержащим:
- "is_valid": boolean (true если модель полностью представляет текст, false иначе)
- "validator_feedback": string (краткое объяснение почему валидно или невалидно)
"""
    ),
)


cv_validator: Runnable = llm.with_structured_output(CVValidatorOutput)


async def cv_validator_node(state: CVBuilderState) -> Union[Dict[str, Any], dict]:
    """
    Validate the CV model against the text.

    Args:
        state: Current workflow state.

    Returns:
        Updated state with validation results.
    """
    if state.get("cv") is not None:
        cv_json = state["cv"].model_dump_json(indent=2)
        prompt = cv_validator_prompt.format(text=state["text"], cv_model_json=cv_json)
        result = await cv_validator.ainvoke(prompt)
        return result.model_dump()
    else:
        return {"is_valid": False, "validator_feedback": None}


async def cv_validator_edge(state: CVBuilderState) -> str:
    """
    Determine the next edge based on validation result.

    Args:
        state: Current workflow state.

    Returns:
        Next node name or END.
    """
    if state.get("is_valid"):
        return END
    elif state["iterations_left"] <= 0:
        return END
    else:
        return "cv_extractor"


# ======== CV Builder Graph ========


user_cv_builder = StateGraph(state_schema=CVBuilderState)
user_cv_builder.add_node("cv_extractor", cv_extractor_node)
user_cv_builder.add_node("cv_validator", cv_validator_node)
user_cv_builder.add_edge(START, "cv_extractor")
user_cv_builder.add_edge("cv_extractor", "cv_validator")
user_cv_builder.add_conditional_edges("cv_validator", cv_validator_edge)


if __name__ == "__main__":
    user_cv_builder = user_cv_builder.compile()

    text = """
    John Doe
    Email: john.doe@example.com
    Phone: (123) 456-7890
    Summary: Experienced software engineer with a passion for developing innovative programs.
    Skills: Python, JavaScript, React

    Experience:
    - Software Engineer at TechCorp (2018-2023)
      - Developed web applications using Python and JavaScript.
      - Led a team of 5 developers.
    - Junior Developer at WebSolutions (2016-2018)
      - Assisted in the development of client websites.
      - Maintained and updated existing codebases.

    Education:
    - B.S. in Computer Science, University of Somewhere (2012-2016)
      - Graduated with Honors.

    Certifications:
    - Certified Scrum Master (CSM)
    - AWS Certified Solutions Architect
    """

    import asyncio

    result = asyncio.run(user_cv_builder.ainvoke(
        {
            "text": text,
            "iterations_left": 3
        },
    ))

    print("Final CV Model:", result["cv"])
