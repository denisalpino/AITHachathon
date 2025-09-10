import sys

from sqlalchemy.orm import Session

from data.sqlalchemy.models.user import User
from data.sqlalchemy.models.user.cv import UserCV, Skills
from data.sqlalchemy.models.user.cv.skills import HardSkill, SoftSkill

sys.path.append(".")

from data.sqlalchemy.models.user.enums import Grade


def test_create_user(db_session: Session):
    """Test creating a user."""
    user = User(user_id="test_user_123")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.id is not None
    assert user.user_id == "test_user_123"


def test_user_with_cv(db_session: Session):
    """Test user with CV relationship."""
    # Create user
    user = User(user_id="test_user_cv")
    db_session.add(user)
    db_session.commit()

    # Create CV
    cv = UserCV(user_id=user.id)
    db_session.add(cv)
    db_session.commit()

    # Create skills
    skills = Skills(user_cv_id=cv.id)
    db_session.add(skills)
    db_session.commit()

    # Add hard skill
    hard_skill = HardSkill(name="Python", score=5, skills_id=skills.id)
    db_session.add(hard_skill)
    db_session.commit()

    # Refresh user to load relationships
    db_session.refresh(user)

    assert user.cv is not None
    assert user.cv.skills is not None
    assert len(user.cv.skills.hard_skills) == 1
    assert user.cv.skills.hard_skills[0].name == "Python"


def test_user_with_gap_analysis(db_session: Session):
    """Test user with gap analysis."""
    from data.sqlalchemy.models.user.gap_analysis import GapAnalysis, SkillGap

    user = User(user_id="test_user_gap")
    db_session.add(user)
    db_session.commit()

    gap = GapAnalysis(user_id=user.id, summary="Test summary")
    db_session.add(gap)
    db_session.commit()

    skill_gap = SkillGap(
        name="JavaScript",
        current=2,
        target=4,
        delta=2,
        gap_analysis_id=gap.id,
        category="hard_skills"
    )
    db_session.add(skill_gap)
    db_session.commit()

    db_session.refresh(user)

    assert user.gap is not None
    assert user.gap.summary == "Test summary"
    assert len(user.gap.skill_gaps) == 1
    assert user.gap.skill_gaps[0].name == "JavaScript"


def test_user_with_roadmap(db_session: Session):
    """Test user with roadmap."""
    from data.sqlalchemy.models.user.roadmap import Roadmap, RoadmapGoal
    from data.sqlalchemy.models.user.enums import RoadmapGoalPriority

    user = User(user_id="test_user_roadmap")
    db_session.add(user)
    db_session.commit()

    roadmap = Roadmap(user_id=user.id)
    db_session.add(roadmap)
    db_session.commit()

    goal = RoadmapGoal(
        title="Become Senior Developer",
        description="Achieve senior level",
        priority=RoadmapGoalPriority.HIGH,
        roadmap_id=roadmap.id
    )
    db_session.add(goal)
    db_session.commit()

    db_session.refresh(user)

    assert user.roadmap is not None
    assert len(user.roadmap.goals) == 1
    assert user.roadmap.goals[0].title == "Become Senior Developer"