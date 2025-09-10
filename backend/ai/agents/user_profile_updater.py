from langgraph.prebuilt.chat_agent_executor import create_react_agent
from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
)
from langchain_core.tools.structured import StructuredTool
from sqlalchemy.orm import Session
from typing import Optional, Any

from ai.state.start_questionnaire_state import StartQuestionnaireState
from ai.llm import llm
from models.user_profile import UserProfile
from database import get_or_create_user_profile, pydantic_to_sqlalchemy, SessionLocal


user_profile_updater_agent_prompt_template = ChatPromptTemplate.from_messages(
    [
        SystemMessagePromptTemplate.from_template(
            """
Ты - агент по обновлению профиля пользователя на основе предоставленных данных.
Твоя задача - анализировать предоставленную информацию и использовать инструмент обновления профиля для сохранения изменений в базе данных.

Обновляй профиль только на основе новых или измененных данных. Убедись, что данные корректны и полны перед обновлением.

Текущий профиль пользователя:
{user_profile}

User ID: {user_id}
"""
        ),
        MessagesPlaceholder("messages"),
    ]
)


from pydantic import BaseModel, Field


class UpdateProfileInput(BaseModel):
    user_profile: dict = Field(..., description="Профиль пользователя для обновления (словарь)")
    user_id: str = Field(..., description="ID пользователя")


async def update_user_profile(user_profile: dict, user_id: str) -> bool:
    """
    Update user profile in the database.

    Args:
        user_profile: The user profile data to save (as dict)
        user_id: The frontend user ID

    Returns:
        bool: True if update was successful, False otherwise
    """
    try:
        # Convert the incoming dict format to match Pydantic model expectations
        converted_profile = {}

        # Handle hard_skills - convert list of strings to list of dicts
        if "hard_skills" in user_profile:
            if isinstance(user_profile["hard_skills"], list):
                converted_profile["hard_skills"] = [
                    {"name": skill} if isinstance(skill, str) else skill
                    for skill in user_profile["hard_skills"]
                ]
            else:
                converted_profile["hard_skills"] = user_profile["hard_skills"]

        # Handle soft_skills - convert list of strings to list of dicts
        if "soft_skills" in user_profile:
            if isinstance(user_profile["soft_skills"], list):
                converted_profile["soft_skills"] = [
                    {"name": skill} if isinstance(skill, str) else skill
                    for skill in user_profile["soft_skills"]
                ]
            else:
                converted_profile["soft_skills"] = user_profile["soft_skills"]

        # Handle tools - convert list of strings to list of dicts
        if "tools" in user_profile:
            if isinstance(user_profile["tools"], list):
                converted_profile["tools"] = [
                    {"name": tool} if isinstance(tool, str) else tool
                    for tool in user_profile["tools"]
                ]
            else:
                converted_profile["tools"] = user_profile["tools"]

        # Handle other fields with defaults
        converted_profile["achievements"] = user_profile.get("achievements", [])
        converted_profile["education"] = user_profile.get("education", [])
        converted_profile["portfolio"] = user_profile.get("portfolio", [])
        converted_profile["experience"] = user_profile.get("experience", [])

        # For now, skip Pydantic validation and work directly with the database
        # This allows partial updates without requiring all fields
        profile_obj = None

        db = SessionLocal()
        try:
            # Get or create user profile
            db_profile = get_or_create_user_profile(db, user_id)

            # Update the database profile directly with converted data
            # Clear existing data
            from database import HardSkill, SoftSkill, Tool, Education, Job, Project, Achievement

            db.query(HardSkill).filter(HardSkill.user_profile_id == db_profile.id).delete()
            db.query(SoftSkill).filter(SoftSkill.user_profile_id == db_profile.id).delete()
            db.query(Tool).filter(Tool.user_profile_id == db_profile.id).delete()
            db.query(Education).filter(Education.user_profile_id == db_profile.id).delete()
            db.query(Job).filter(Job.user_profile_id == db_profile.id).delete()
            db.query(Project).filter(Project.user_profile_id == db_profile.id).delete()
            db.query(Achievement).filter(Achievement.user_profile_id == db_profile.id).delete()

            # Add hard skills
            for skill in converted_profile.get("hard_skills", []):
                if isinstance(skill, dict) and "name" in skill:
                    db_skill = HardSkill(name=skill["name"], user_profile_id=db_profile.id)
                    db.add(db_skill)

            # Add soft skills
            for skill in converted_profile.get("soft_skills", []):
                if isinstance(skill, dict) and "name" in skill:
                    db_skill = SoftSkill(name=skill["name"], user_profile_id=db_profile.id)
                    db.add(db_skill)

            # Add tools
            for tool in converted_profile.get("tools", []):
                if isinstance(tool, dict) and "name" in tool:
                    db_tool = Tool(name=tool["name"], user_profile_id=db_profile.id)
                    db.add(db_tool)

            # Add achievements
            for achievement in converted_profile.get("achievements", []):
                if (
                    isinstance(achievement, dict)
                    and "title" in achievement
                    and "description" in achievement
                ):
                    db_achievement = Achievement(
                        title=achievement["title"],
                        description=achievement["description"],
                        user_profile_id=db_profile.id,
                    )
                    db.add(db_achievement)

            # Add education
            for edu in converted_profile.get("education", []):
                if isinstance(edu, dict):
                    db_edu = Education(
                        institution=edu.get("institution", ""),
                        program=edu.get("program", ""),
                        level=edu.get("level", "ONLINE_COURSE"),
                        start_date=edu.get("start_date"),
                        end_date=edu.get("end_date"),
                        gpa=edu.get("gpa"),
                        key_subjects=edu.get("key_subjects", []),
                        user_profile_id=db_profile.id,
                    )
                    db.add(db_edu)

            # Add jobs
            for job in converted_profile.get("experience", []):
                if isinstance(job, dict):
                    db_job = Job(
                        company=job.get("company", ""),
                        position=job.get("position", ""),
                        responsibilities=job.get("responsibilities", []),
                        results=job.get("results", []),
                        grade=job.get("grade", "JUNIOR"),
                        start_date=job.get("start_date"),
                        end_date=job.get("end_date"),
                        format=job.get("format"),
                        country=job.get("country"),
                        city=job.get("city"),
                        user_profile_id=db_profile.id,
                    )
                    db.add(db_job)

            # Add projects
            for project in converted_profile.get("portfolio", []):
                if isinstance(project, dict):
                    db_project = Project(
                        name=project.get("name", ""),
                        description=project.get("description", ""),
                        responsibilities=project.get("responsibilities", []),
                        results=project.get("results", []),
                        grade=project.get("grade", "JUNIOR"),
                        start_date=project.get("start_date"),
                        end_date=project.get("end_date"),
                        format=project.get("format"),
                        user_profile_id=db_profile.id,
                    )
                    db.add(db_project)

            db.commit()
            return True
        finally:
            db.close()
    except Exception as e:
        print(f"Error updating user profile: {e}")
        return False


user_profile_updater_agent_tools = [
    StructuredTool.from_function(
        name=update_user_profile.__name__,
        description="Обновляет профиль пользователя на основе предоставленных данных. Принимает словарь с профилем пользователя и user_id, возвращает True, если обновление прошло успешно, иначе False.",
        coroutine=update_user_profile,
        args_schema=UpdateProfileInput,
    )
]


user_profile_updater_agent = create_react_agent(
    name="user_profile_updater_agent",
    model=llm,
    tools=user_profile_updater_agent_tools,
    prompt=user_profile_updater_agent_prompt_template,
    state_schema=StartQuestionnaireState,
)
