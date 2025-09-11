import sys
from typing import TypedDict, Dict, Any, Union, Optional, Annotated, NotRequired, List

from pydantic import BaseModel, Field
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
from data.models.user.cv.skills import SoftSkill, HardSkill, Tool, Language
from data.models.user.cv.skills_and_experience_confirmation import Achievement, Education, Project, Job
from data.models.user.cv.drivers import Drivers
from data.models.user.cv.preferences import JobPreferences, EducationPreferences
from ai.llm import llm
import asyncio


# Temporary models for separate field extraction
class SoftSkillsModel(BaseModel):
    soft_skills: List[SoftSkill] = Field(default_factory=list, description="Список софт-скиллов")


class HardSkillsModel(BaseModel):
    hard_skills: List[HardSkill] = Field(default_factory=list, description="Список хард-скиллов")


class ToolsModel(BaseModel):
    tools: List[Tool] = Field(default_factory=list, description="Список инструментов")


class LanguagesModel(BaseModel):
    languages: List[Language] = Field(default_factory=list, description="Языки и уровень владения")


class AchievementsModel(BaseModel):
    achievements: List[Achievement] = Field(default_factory=list, description="Достижения")


class EducationModel(BaseModel):
    education: List[Education] = Field(default_factory=list, description="Образование")


class PortfolioModel(BaseModel):
    portfolio: List[Project] = Field(default_factory=list, description="Портфолио проектов")


class ExperienceModel(BaseModel):
    experience: List[Job] = Field(default_factory=list, description="Опыт работы")


class GoalModel(BaseModel):
    goal: str | None = Field(None, description="Постановка личностной цели")


class DreamModel(BaseModel):
    dream: str | None = Field(None, description="Постановка мечты")


class InterestsModel(BaseModel):
    interests: List[str] = Field(default_factory=list, description="Список названий интересов")


class JobPreferencesModel(BaseModel):
    job: JobPreferences | None = Field(None, description="Предпочтения при выборе работы")


class EducationPreferencesModel(BaseModel):
    education: EducationPreferences | None = Field(None, description="Образовательные предпочтения")


async def get_model_extractor(model: BaseModel) -> Runnable:
    return create_extractor(
        llm=llm,
        tools=[model],
        tool_choice=model.__name__,
    )


async def extract_user_cv_from_context(context: str) -> Optional[UserCV]:

    # Create extractors for Skills subfields
    soft_skills_extractor, hard_skills_extractor, tools_extractor, languages_extractor = await asyncio.gather(
        get_model_extractor(SoftSkillsModel),
        get_model_extractor(HardSkillsModel),
        get_model_extractor(ToolsModel),
        get_model_extractor(LanguagesModel)
    )

    # Create extractors for SkillsAndExperienceConfirmation subfields
    achievements_extractor, education_extractor, portfolio_extractor, experience_extractor = await asyncio.gather(
        get_model_extractor(AchievementsModel),
        get_model_extractor(EducationModel),
        get_model_extractor(PortfolioModel),
        get_model_extractor(ExperienceModel)
    )

    # Create extractors for Drivers subfields
    goal_extractor, dream_extractor, interests_extractor = await asyncio.gather(
        get_model_extractor(GoalModel),
        get_model_extractor(DreamModel),
        get_model_extractor(InterestsModel)
    )

    # Create extractors for Preferences subfields
    job_preferences_extractor, education_preferences_extractor = await asyncio.gather(
        get_model_extractor(JobPreferencesModel),
        get_model_extractor(EducationPreferencesModel)
    )

    # Define prompts for Skills
    soft_skills_prompt = f"""Extract soft skills from the following context:
<context>
{context}
</context>"""

    hard_skills_prompt = f"""Extract hard skills from the following context:
<context>
{context}
</context>"""

    tools_prompt = f"""Extract tools from the following context:
<context>
{context}
</context>"""

    languages_prompt = f"""Extract languages from the following context:
<context>
{context}
</context>"""

    # Define prompts for SkillsAndExperienceConfirmation
    achievements_prompt = f"""Extract achievements from the following context:
<context>
{context}
</context>"""

    education_prompt = f"""Extract education from the following context:
<context>
{context}
</context>"""

    portfolio_prompt = f"""Extract portfolio projects from the following context:
<context>
{context}
</context>"""

    experience_prompt = f"""Extract work experience from the following context:
<context>
{context}
</context>"""

    # Define prompts for Drivers
    goal_prompt = f"""Extract personal goal from the following context:
<context>
{context}
</context>"""

    dream_prompt = f"""Extract dream from the following context:
<context>
{context}
</context>"""

    interests_prompt = f"""Extract interests from the following context:
<context>
{context}
</context>"""

    # Define prompts for Preferences
    job_preferences_prompt = f"""Extract job preferences from the following context:
<context>
{context}
</context>"""

    education_preferences_prompt = f"""Extract education preferences from the following context:
<context>
{context}
</context>"""

    # Invoke all extractors concurrently
    results = await asyncio.gather(
        soft_skills_extractor.ainvoke(soft_skills_prompt),
        hard_skills_extractor.ainvoke(hard_skills_prompt),
        tools_extractor.ainvoke(tools_prompt),
        languages_extractor.ainvoke(languages_prompt),
        achievements_extractor.ainvoke(achievements_prompt),
        education_extractor.ainvoke(education_prompt),
        portfolio_extractor.ainvoke(portfolio_prompt),
        experience_extractor.ainvoke(experience_prompt),
        goal_extractor.ainvoke(goal_prompt),
        dream_extractor.ainvoke(dream_prompt),
        interests_extractor.ainvoke(interests_prompt),
        job_preferences_extractor.ainvoke(job_preferences_prompt),
        education_preferences_extractor.ainvoke(education_preferences_prompt)
    )

    # Extract data from results
    soft_skills = results[0]["responses"][0].soft_skills if results[0]["responses"] else []
    hard_skills = results[1]["responses"][0].hard_skills if results[1]["responses"] else []
    tools = results[2]["responses"][0].tools if results[2]["responses"] else []
    languages = results[3]["responses"][0].languages if results[3]["responses"] else []

    achievements = results[4]["responses"][0].achievements if results[4]["responses"] else []
    education = results[5]["responses"][0].education if results[5]["responses"] else []
    portfolio = results[6]["responses"][0].portfolio if results[6]["responses"] else []
    experience = results[7]["responses"][0].experience if results[7]["responses"] else []

    goal = results[8]["responses"][0].goal if results[8]["responses"] else None
    dream = results[9]["responses"][0].dream if results[9]["responses"] else None
    interests = results[10]["responses"][0].interests if results[10]["responses"] else []

    job_preferences = results[11]["responses"][0].job if results[11]["responses"] else None
    education_preferences = results[12]["responses"][0].education if results[12]["responses"] else None

    # Construct models
    skills = Skills(
        soft_skills=soft_skills,
        hard_skills=hard_skills,
        tools=tools,
        languages=languages
    )

    skills_and_experience_confirmation = SkillsAndExperienceConfirmation(
        achievements=achievements,
        education=education,
        portfolio=portfolio,
        experience=experience
    )

    drivers = Drivers(
        goal=goal,
        dream=dream,
        interests=interests
    )

    preferences = Preferences(
        job=job_preferences,
        education=education_preferences
    )

    # Construct UserCV
    user_cv = UserCV(
        skills=skills,
        skills_and_experience_confirmation=skills_and_experience_confirmation,
        drivers=drivers,
        preferences=preferences
    )

    return user_cv


async def update_user_cv_from_context(user_cv: UserCV, context: str) -> UserCV:

    # Create extractors for Skills subfields
    soft_skills_extractor, hard_skills_extractor, tools_extractor, languages_extractor = await asyncio.gather(
        get_model_extractor(SoftSkillsModel),
        get_model_extractor(HardSkillsModel),
        get_model_extractor(ToolsModel),
        get_model_extractor(LanguagesModel)
    )

    # Create extractors for SkillsAndExperienceConfirmation subfields
    achievements_extractor, education_extractor, portfolio_extractor, experience_extractor = await asyncio.gather(
        get_model_extractor(AchievementsModel),
        get_model_extractor(EducationModel),
        get_model_extractor(PortfolioModel),
        get_model_extractor(ExperienceModel)
    )

    # Create extractors for Drivers subfields
    goal_extractor, dream_extractor, interests_extractor = await asyncio.gather(
        get_model_extractor(GoalModel),
        get_model_extractor(DreamModel),
        get_model_extractor(InterestsModel)
    )

    # Create extractors for Preferences subfields
    job_preferences_extractor, education_preferences_extractor = await asyncio.gather(
        get_model_extractor(JobPreferencesModel),
        get_model_extractor(EducationPreferencesModel)
    )

    # Define prompts for Skills with existing data
    soft_skills_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update soft skills to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills and user_cv.skills.soft_skills:
        soft_skills_prompt["existing"] = {"SoftSkillsModel": {"soft_skills": user_cv.skills.soft_skills}}

    hard_skills_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update hard skills to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills and user_cv.skills.hard_skills:
        hard_skills_prompt["existing"] = {"HardSkillsModel": {"hard_skills": user_cv.skills.hard_skills}}

    tools_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update tools to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills and user_cv.skills.tools:
        tools_prompt["existing"] = {"ToolsModel": {"tools": user_cv.skills.tools}}

    languages_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update languages to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills and user_cv.skills.languages:
        languages_prompt["existing"] = {"LanguagesModel": {"languages": user_cv.skills.languages}}

    # Define prompts for SkillsAndExperienceConfirmation with existing data
    achievements_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update achievements to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills_and_experience_confirmation and user_cv.skills_and_experience_confirmation.achievements:
        achievements_prompt["existing"] = {"AchievementsModel": {"achievements": user_cv.skills_and_experience_confirmation.achievements}}

    education_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update education to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills_and_experience_confirmation and user_cv.skills_and_experience_confirmation.education:
        education_prompt["existing"] = {"EducationModel": {"education": user_cv.skills_and_experience_confirmation.education}}

    portfolio_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update portfolio to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills_and_experience_confirmation and user_cv.skills_and_experience_confirmation.portfolio:
        portfolio_prompt["existing"] = {"PortfolioModel": {"portfolio": user_cv.skills_and_experience_confirmation.portfolio}}

    experience_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update work experience to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.skills_and_experience_confirmation and user_cv.skills_and_experience_confirmation.experience:
        experience_prompt["existing"] = {"ExperienceModel": {"experience": user_cv.skills_and_experience_confirmation.experience}}

    # Define prompts for Drivers with existing data
    goal_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update personal goal to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.drivers and user_cv.drivers.goal:
        goal_prompt["existing"] = {"GoalModel": {"goal": user_cv.drivers.goal}}

    dream_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update dream to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.drivers and user_cv.drivers.dream:
        dream_prompt["existing"] = {"DreamModel": {"dream": user_cv.drivers.dream}}

    interests_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update interests to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.drivers and user_cv.drivers.interests:
        interests_prompt["existing"] = {"InterestsModel": {"interests": user_cv.drivers.interests}}

    # Define prompts for Preferences with existing data
    job_preferences_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update job preferences to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.preferences and user_cv.preferences.job:
        job_preferences_prompt["existing"] = {"JobPreferencesModel": {"job": user_cv.preferences.job.model_dump()}}

    education_preferences_prompt = {
        "messages": [
            {
                "role": "user",
                "content": f"""Update education preferences to incorporate new information from the following conversation:
<convo>
{context}
</convo>""",
            }
        ],
    }
    if user_cv.preferences and user_cv.preferences.education:
        education_preferences_prompt["existing"] = {"EducationPreferencesModel": {"education": user_cv.preferences.education.model_dump()}}

    # Invoke all extractors concurrently
    results = await asyncio.gather(
        soft_skills_extractor.ainvoke(soft_skills_prompt),
        hard_skills_extractor.ainvoke(hard_skills_prompt),
        tools_extractor.ainvoke(tools_prompt),
        languages_extractor.ainvoke(languages_prompt),
        achievements_extractor.ainvoke(achievements_prompt),
        education_extractor.ainvoke(education_prompt),
        portfolio_extractor.ainvoke(portfolio_prompt),
        experience_extractor.ainvoke(experience_prompt),
        goal_extractor.ainvoke(goal_prompt),
        dream_extractor.ainvoke(dream_prompt),
        interests_extractor.ainvoke(interests_prompt),
        job_preferences_extractor.ainvoke(job_preferences_prompt),
        education_preferences_extractor.ainvoke(education_preferences_prompt)
    )

    # Extract data from results, fallback to existing if no new data
    soft_skills = results[0]["responses"][0].soft_skills if results[0]["responses"] else (user_cv.skills.soft_skills if user_cv.skills else [])
    hard_skills = results[1]["responses"][0].hard_skills if results[1]["responses"] else (user_cv.skills.hard_skills if user_cv.skills else [])
    tools = results[2]["responses"][0].tools if results[2]["responses"] else (user_cv.skills.tools if user_cv.skills else [])
    languages = results[3]["responses"][0].languages if results[3]["responses"] else (user_cv.skills.languages if user_cv.skills else [])

    achievements = results[4]["responses"][0].achievements if results[4]["responses"] else (user_cv.skills_and_experience_confirmation.achievements if user_cv.skills_and_experience_confirmation else [])
    education = results[5]["responses"][0].education if results[5]["responses"] else (user_cv.skills_and_experience_confirmation.education if user_cv.skills_and_experience_confirmation else [])
    portfolio = results[6]["responses"][0].portfolio if results[6]["responses"] else (user_cv.skills_and_experience_confirmation.portfolio if user_cv.skills_and_experience_confirmation else [])
    experience = results[7]["responses"][0].experience if results[7]["responses"] else (user_cv.skills_and_experience_confirmation.experience if user_cv.skills_and_experience_confirmation else [])

    goal = results[8]["responses"][0].goal if results[8]["responses"] else (user_cv.drivers.goal if user_cv.drivers else None)
    dream = results[9]["responses"][0].dream if results[9]["responses"] else (user_cv.drivers.dream if user_cv.drivers else None)
    interests = results[10]["responses"][0].interests if results[10]["responses"] else (user_cv.drivers.interests if user_cv.drivers else [])

    job_preferences = results[11]["responses"][0].job if results[11]["responses"] else (user_cv.preferences.job if user_cv.preferences else None)
    education_preferences = results[12]["responses"][0].education if results[12]["responses"] else (user_cv.preferences.education if user_cv.preferences else None)

    from pprint import pprint
    for r in results:
        print("--------------------------------")
        pprint(r)

    # Construct models
    skills = Skills(
        soft_skills=soft_skills,
        hard_skills=hard_skills,
        tools=tools,
        languages=languages
    )

    skills_and_experience_confirmation = SkillsAndExperienceConfirmation(
        achievements=achievements,
        education=education,
        portfolio=portfolio,
        experience=experience
    )

    drivers = Drivers(
        goal=goal,
        dream=dream,
        interests=interests
    )

    preferences = Preferences(
        job=job_preferences,
        education=education_preferences
    )

    # Construct updated UserCV
    updated_user_cv = UserCV(
        skills=skills,
        skills_and_experience_confirmation=skills_and_experience_confirmation,
        drivers=drivers,
        preferences=preferences
    )

    return updated_user_cv
