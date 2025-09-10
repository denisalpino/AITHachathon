import sys

from sqlalchemy.orm import Session

sys.path.append(".")

from data.sqlalchemy.models.user.cv import UserCV, Skills, SkillsAndExperienceConfirmation
from data.sqlalchemy.models.user.cv.skills import HardSkill, SoftSkill, Language
from data.sqlalchemy.models.user.cv.skills_and_experience_confirmation import Education, Job
from data.sqlalchemy.models.user.cv.drivers import Drivers
from data.sqlalchemy.models.user.cv.preferences import Preferences, JobPreferences
from data.sqlalchemy.models.user.enums import EducationLevel, Grade, LanguageProficiency, JobFormat, JobType


def test_create_cv(db_session: Session):
    """Test creating a CV."""
    from data.sqlalchemy.models.user import User

    user = User(user_id="test_cv_user")
    db_session.add(user)
    db_session.commit()

    cv = UserCV(user_id=user.id)
    db_session.add(cv)
    db_session.commit()

    assert cv.id is not None
    assert cv.user_id == user.id


def test_skills_with_hard_soft_tools_languages(db_session: Session):
    """Test skills with hard skills, soft skills, tools, and languages."""
    from data.sqlalchemy.models.user import User
    from data.sqlalchemy.models.user.cv import UserCV

    user = User(user_id="test_skills_user")
    db_session.add(user)
    db_session.commit()

    cv = UserCV(user_id=user.id)
    db_session.add(cv)
    db_session.commit()

    skills = Skills(user_cv_id=cv.id)
    db_session.add(skills)
    db_session.commit()

    # Add hard skill
    hard_skill = HardSkill(name="Python", score=5, skills_id=skills.id)
    db_session.add(hard_skill)

    # Add soft skill
    soft_skill = SoftSkill(name="Communication", score=4, skills_id=skills.id)
    db_session.add(soft_skill)

    # Add tool
    tool = HardSkill(name="Git", score=4, skills_id=skills.id)  # Using HardSkill for tool
    db_session.add(tool)

    # Add language
    language = Language(name="English", level=LanguageProficiency.C1, skills_id=skills.id)
    db_session.add(language)

    db_session.commit()
    db_session.refresh(skills)

    assert len(skills.hard_skills) == 2  # Python and Git
    assert len(skills.soft_skills) == 1
    assert len(skills.languages) == 1
    assert skills.languages[0].level == LanguageProficiency.C1


def test_education_and_job(db_session: Session):
    """Test education and job models."""
    from data.sqlalchemy.models.user import User
    from data.sqlalchemy.models.user.cv import UserCV

    user = User(user_id="test_edu_job_user")
    db_session.add(user)
    db_session.commit()

    cv = UserCV(user_id=user.id)
    db_session.add(cv)
    db_session.commit()

    sec = SkillsAndExperienceConfirmation(user_cv_id=cv.id)
    db_session.add(sec)
    db_session.commit()

    # Add education
    education = Education(
        institution="Test University",
        program="Computer Science",
        level=EducationLevel.BACHALOR,
        start_date="2020-09-01",
        end_date="2024-06-01",
        gpa="4.0",
        skills_and_experience_confirmation_id=sec.id
    )
    db_session.add(education)

    # Add job
    job = Job(
        company="Test Company",
        position="Developer",
        responsibilities=["Develop software"],
        results=["Delivered projects"],
        grade=Grade.JUNIOR,
        start_date="2024-07-01",
        format=JobFormat.REMOTE,
        skills_and_experience_confirmation_id=sec.id
    )
    db_session.add(job)

    db_session.commit()
    db_session.refresh(sec)

    assert len(sec.educations) == 1
    assert sec.educations[0].institution == "Test University"
    assert len(sec.jobs) == 1
    assert sec.jobs[0].company == "Test Company"


def test_drivers_and_preferences(db_session: Session):
    """Test drivers and preferences."""
    from data.sqlalchemy.models.user import User
    from data.sqlalchemy.models.user.cv import UserCV

    user = User(user_id="test_drivers_prefs_user")
    db_session.add(user)
    db_session.commit()

    cv = UserCV(user_id=user.id)
    db_session.add(cv)
    db_session.commit()

    # Add drivers
    drivers = Drivers(
        goal="Become expert",
        dream="Start my own company",
        interests=["AI", "Programming"],
        user_cv_id=cv.id
    )
    db_session.add(drivers)

    # Add preferences
    preferences = Preferences(user_cv_id=cv.id)
    db_session.add(preferences)
    db_session.commit()

    job_prefs = JobPreferences(
        grade=Grade.MIDDLE,
        format=JobFormat.REMOTE,
        type=JobType.FULL_TIME,
        salary_from=50000,
        salary_to=80000,
        preferences_id=preferences.id
    )
    db_session.add(job_prefs)
    db_session.commit()

    db_session.refresh(cv)

    assert cv.drivers is not None
    assert cv.drivers.goal == "Become expert"
    assert cv.preferences is not None
    assert cv.preferences.job.grade == Grade.MIDDLE