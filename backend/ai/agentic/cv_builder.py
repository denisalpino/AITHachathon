import sys
from typing import TypedDict, Dict, Any, Union, Optional, Annotated, NotRequired

from pydantic import BaseModel
from langgraph.graph import END, START, StateGraph
from langchain_core.runnables import Runnable
from langchain_core.messages import AIMessage, HumanMessage
from langchain.prompts import HumanMessagePromptTemplate
from trustcall import create_extractor

sys.path.append(".")

from data.models.user.cv.cv import (
    Skills,
    SkillsAndExperienceConfirmation,
    Drivers,
    Preferences,
    UserCV,
)
from ai.llm import llm
import asyncio


async def get_model_extractor(model: BaseModel) -> Runnable:
    return create_extractor(
        llm=llm,
        tools=[model],
        tool_choice=model.__name__,
    )


async def extract_user_cv_from_context(context: str) -> Optional[UserCV]:
    
    # Create extractors concurrently
    skills_extractor, skills_and_experience_confirmation_extractor, drivers_extractor, preferences_extractor = await asyncio.gather(
        get_model_extractor(Skills),
        get_model_extractor(SkillsAndExperienceConfirmation),
        get_model_extractor(Drivers),
        get_model_extractor(Preferences)
    )
    
    # Define prompts
    skills_prompt = f"""Extract Skills (JSON doc) from the following context:
<context>
{context}
</context>"""
    
    skills_and_experience_confirmation_prompt = f"""Extract SkillsAndExperienceConfirmation (JSON doc) from the following context:
<context>
{context}
</context>"""
    
    drivers_prompt = f"""Extract Drivers (JSON doc) from the following context:
<context>
{context}
</context>"""
    
    preferences_prompt = f"""Extract Preferences (JSON doc) from the following context:
<context>
{context}
</context>"""
    
    # Invoke extractors concurrently
    skills_result, skills_and_experience_confirmation_result, drivers_result, preferences_result = await asyncio.gather(
        skills_extractor.ainvoke(skills_prompt),
        skills_and_experience_confirmation_extractor.ainvoke(skills_and_experience_confirmation_prompt),
        drivers_extractor.ainvoke(drivers_prompt),
        preferences_extractor.ainvoke(preferences_prompt)
    )
    
    # Extract data from results
    skills = skills_result["responses"][0] if skills_result["responses"] else None
    skills_and_experience_confirmation = skills_and_experience_confirmation_result["responses"][0] if skills_and_experience_confirmation_result["responses"] else None
    drivers = drivers_result["responses"][0] if drivers_result["responses"] else None
    preferences = preferences_result["responses"][0] if preferences_result["responses"] else None
    
    # Construct UserCV
    user_cv = UserCV(
        skills=skills,
        skills_and_experience_confirmation=skills_and_experience_confirmation,
        drivers=drivers,
        preferences=preferences
    )
    
    return user_cv


async def update_user_cv_from_context(user_cv: UserCV, context: str) -> UserCV:

    # Create extractors concurrently
    skills_extractor, skills_and_experience_confirmation_extractor, drivers_extractor, preferences_extractor = await asyncio.gather(
        get_model_extractor(Skills),
        get_model_extractor(SkillsAndExperienceConfirmation),
        get_model_extractor(Drivers),
        get_model_extractor(Preferences)
    )
    
    # Define prompts with existing data
    skills_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update the Skills (JSON doc) to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
        "existing": {"Skills": user_cv.skills.model_dump() if user_cv.skills else None},
    }
    
    skills_and_experience_confirmation_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update the SkillsAndExperienceConfirmation (JSON doc) to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
        "existing": {"SkillsAndExperienceConfirmation": user_cv.skills_and_experience_confirmation.model_dump() if user_cv.skills_and_experience_confirmation else None},
    }
    
    drivers_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update the Drivers (JSON doc) to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
        "existing": {"Drivers": user_cv.drivers.model_dump() if user_cv.drivers else None},
    }
    
    preferences_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update the Preferences (JSON doc) to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
        "existing": {"Preferences": user_cv.preferences.model_dump() if user_cv.preferences else None},
    }
    
    # Invoke extractors concurrently
    skills_result, skills_and_experience_confirmation_result, drivers_result, preferences_result = await asyncio.gather(
        skills_extractor.ainvoke(skills_prompt),
        skills_and_experience_confirmation_extractor.ainvoke(skills_and_experience_confirmation_prompt),
        drivers_extractor.ainvoke(drivers_prompt),
        preferences_extractor.ainvoke(preferences_prompt)
    )
    
    # Extract data from results
    skills = skills_result["responses"][0] if skills_result["responses"] else user_cv.skills
    skills_and_experience_confirmation = skills_and_experience_confirmation_result["responses"][0] if skills_and_experience_confirmation_result["responses"] else user_cv.skills_and_experience_confirmation
    drivers = drivers_result["responses"][0] if drivers_result["responses"] else user_cv.drivers
    preferences = preferences_result["responses"][0] if preferences_result["responses"] else user_cv.preferences
    
    # Construct updated UserCV
    updated_user_cv = UserCV(
        skills=skills,
        skills_and_experience_confirmation=skills_and_experience_confirmation,
        drivers=drivers,
        preferences=preferences
    )
    
    return updated_user_cv
