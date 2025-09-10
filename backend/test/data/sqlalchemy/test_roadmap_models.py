import sys

from datetime import date
from sqlalchemy.orm import Session

sys.path.append(".")

from data.sqlalchemy.models.user.roadmap import Roadmap, RoadmapGoal, RoadmapStep, StepLog, RoadmapArtifact
from data.sqlalchemy.models.user.enums import RoadmapGoalPriority, RoadmapStepType, RoadmapStepStatus


def test_create_roadmap(db_session: Session):
    """Test creating a roadmap."""
    from data.sqlalchemy.models.user import User

    user = User(user_id="test_roadmap_user")
    db_session.add(user)
    db_session.commit()

    roadmap = Roadmap(user_id=user.id)
    db_session.add(roadmap)
    db_session.commit()

    assert roadmap.id is not None
    assert roadmap.user_id == user.id


def test_roadmap_with_goals_and_steps(db_session: Session):
    """Test roadmap with goals and steps."""
    from data.sqlalchemy.models.user import User

    user = User(user_id="test_roadmap_full_user")
    db_session.add(user)
    db_session.commit()

    roadmap = Roadmap(user_id=user.id)
    db_session.add(roadmap)
    db_session.commit()

    # Add goal
    goal = RoadmapGoal(
        title="Master Python",
        description="Become proficient in Python",
        priority=RoadmapGoalPriority.HIGH,
        due_date=date(2025, 12, 31),
        success_criteria=["Complete 5 projects", "Get certification"],
        roadmap_id=roadmap.id
    )
    db_session.add(goal)
    db_session.commit()

    # Add step
    step = RoadmapStep(
        title="Learn basics",
        type=RoadmapStepType.COURSE,
        status=RoadmapStepStatus.IN_PROGRESS,
        start_date=date(2024, 9, 1),
        due_date=date(2024, 10, 1),
        effort_hours=20,
        deps=["step_1"],
        tags=["Python", "Basics"],
        notes_user="Starting with basics",
        goal_ids=["goal_1"],
        roadmap_id=roadmap.id
    )
    db_session.add(step)
    db_session.commit()

    # Add step log
    step_log = StepLog(
        timestamp=date(2024, 9, 10),
        status=RoadmapStepStatus.IN_PROGRESS,
        note="Started the course",
        roadmap_step_id=step.id
    )
    db_session.add(step_log)

    # Add artifact
    artifact = RoadmapArtifact(
        kind="link",
        url="https://example.com/course",
        meta={"type": "course_link"},
        roadmap_step_id=step.id
    )
    db_session.add(artifact)

    db_session.commit()
    db_session.refresh(roadmap)

    assert len(roadmap.goals) == 1
    assert roadmap.goals[0].title == "Master Python"
    assert len(roadmap.steps) == 1
    assert roadmap.steps[0].title == "Learn basics"
    assert len(roadmap.steps[0].logs) == 1
    assert len(roadmap.steps[0].artifacts) == 1
    assert roadmap.steps[0].artifacts[0].url == "https://example.com/course"