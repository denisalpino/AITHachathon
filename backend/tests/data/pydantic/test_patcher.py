"""
Tests for backend/data/pydantic/patcher.py

This module contains comprehensive tests for the draft model factory and patching functionality.
"""
import sys

import pytest
from datetime import datetime
from uuid import UUID
from typing import Optional, List

from pydantic import BaseModel, Field, ValidationError

sys.path.insert(0, ".")

# Import the patcher module components
from data.pydantic.patcher import (
    gen_id,
    DraftContainerBase,
    DraftFactory,
    create_draft_model,
    create_draft_container,
    _convert_draft_to_final,
    ModelPatcher,
    draft_factory,
)

# Import models for testing
from data.pydantic.models.user.user import User
from data.pydantic.models.user.cv.cv import UserCV
from data.pydantic.models.user.cv.skills import Skills, HardSkill, SoftSkill, Tool, Language
from data.pydantic.models.user.cv.enums import LanguageProficiency


# Test models for basic functionality
class SimpleModel(BaseModel):
    name: str
    age: int


class NestedModel(BaseModel):
    title: str
    items: List[SimpleModel]


class OptionalModel(BaseModel):
    required_field: str
    optional_field: Optional[str] = None


class TestGenId:
    """Tests for the gen_id function."""

    def test_gen_id_returns_string(self):
        """Test that gen_id returns a string."""
        result = gen_id()
        assert isinstance(result, str)

    def test_gen_id_returns_valid_uuid(self):
        """Test that gen_id returns a valid UUID string."""
        result = gen_id()
        # Should be able to create UUID from the string
        UUID(result)

    def test_gen_id_uniqueness(self):
        """Test that gen_id generates unique values."""
        ids = {gen_id() for _ in range(100)}
        assert len(ids) == 100  # All should be unique


class TestDraftContainerBase:
    """Tests for the DraftContainerBase class."""

    def test_initialization(self):
        """Test basic initialization of DraftContainerBase."""
        container = DraftContainerBase()
        assert isinstance(container.draft_id, str)
        assert isinstance(container.created_at, datetime)
        assert isinstance(container.updated_at, datetime)
        assert container.version == 0

    def test_touch_updates_timestamp_and_version(self):
        """Test that touch() updates updated_at and increments version."""
        container = DraftContainerBase()
        original_updated_at = container.updated_at
        original_version = container.version

        # Wait a tiny bit to ensure timestamp difference
        import time
        time.sleep(0.001)

        container.touch()

        assert container.updated_at > original_updated_at
        assert container.version == original_version + 1

    def test_created_at_not_changed_by_touch(self):
        """Test that created_at remains unchanged after touch()."""
        container = DraftContainerBase()
        original_created_at = container.created_at

        container.touch()

        assert container.created_at == original_created_at


class TestDraftFactory:
    """Tests for the DraftFactory class."""

    def test_create_draft_model_simple(self):
        """Test creating a draft model from a simple model."""
        factory = DraftFactory()
        DraftSimpleModel = factory.create_draft_model(SimpleModel)

        # Check that it's a Pydantic model
        assert issubclass(DraftSimpleModel, BaseModel)

        # Check field names
        assert "name" in DraftSimpleModel.model_fields
        assert "age" in DraftSimpleModel.model_fields
        assert "id" in DraftSimpleModel.model_fields  # Should have id field

        # Check that fields are optional
        name_field = DraftSimpleModel.model_fields["name"]
        age_field = DraftSimpleModel.model_fields["age"]

        # The annotation should be Optional
        assert hasattr(name_field.annotation, "__origin__") or "Optional" in str(name_field.annotation)

    def test_create_draft_model_without_id(self):
        """Test creating a draft model without adding id field."""
        factory = DraftFactory()
        DraftSimpleModel = factory.create_draft_model(SimpleModel, add_id=False)

        assert "id" not in DraftSimpleModel.model_fields

    def test_create_draft_model_with_optional_fields(self):
        """Test creating a draft model with already optional fields."""
        factory = DraftFactory()
        DraftOptionalModel = factory.create_draft_model(OptionalModel)

        # Should still work and preserve optionality
        instance = DraftOptionalModel(required_field="test")
        assert instance.required_field == "test"
        assert instance.optional_field is None

    def test_create_draft_model_with_list(self):
        """Test creating a draft model with list fields."""
        factory = DraftFactory()
        DraftNestedModel = factory.create_draft_model(NestedModel)

        # Should handle list of models
        assert "items" in DraftNestedModel.model_fields

    def test_draft_model_caching(self):
        """Test that draft models are cached."""
        factory = DraftFactory()

        # Create the same draft model twice
        Draft1 = factory.create_draft_model(SimpleModel)
        Draft2 = factory.create_draft_model(SimpleModel)

        # Should be the same class (cached)
        assert Draft1 is Draft2

    def test_create_draft_container(self):
        """Test creating a draft container."""
        factory = DraftFactory()
        DraftContainer = factory.create_draft_container(SimpleModel)

        # Should be a subclass of DraftContainerBase
        assert issubclass(DraftContainer, DraftContainerBase)

        # Should have the model fields
        assert "name" in DraftContainer.model_fields
        assert "age" in DraftContainer.model_fields

        # Should have metadata fields
        assert "draft_id" in DraftContainer.model_fields
        assert "created_at" in DraftContainer.model_fields
        assert "updated_at" in DraftContainer.model_fields
        assert "version" in DraftContainer.model_fields

    def test_draft_container_to_final_success(self):
        """Test converting draft container to final model when all required fields are present."""
        factory = DraftFactory()
        DraftContainer = factory.create_draft_container(SimpleModel)

        container = DraftContainer(name="Test", age=25)
        final_model = container.to_final()

        assert isinstance(final_model, SimpleModel)
        assert final_model.name == "Test"
        assert final_model.age == 25

    def test_draft_container_to_final_missing_fields(self):
        """Test converting draft container to final model when required fields are missing."""
        factory = DraftFactory()
        DraftContainer = factory.create_draft_container(SimpleModel)

        container = DraftContainer(name="Test")  # Missing age

        with pytest.raises(ValidationError):
            container.to_final()

    def test_draft_container_missing_fields_method(self):
        """Test the missing_fields method."""
        factory = DraftFactory()
        DraftContainer = factory.create_draft_container(SimpleModel)

        container = DraftContainer(name="Test")  # Missing age
        errors = container.missing_fields()

        assert len(errors) > 0
        assert "age" in str(errors[0])

    def test_draft_container_missing_fields_complete(self):
        """Test the missing_fields method when all fields are present."""
        factory = DraftFactory()
        DraftContainer = factory.create_draft_container(SimpleModel)

        container = DraftContainer(name="Test", age=25)
        errors = container.missing_fields()

        assert len(errors) == 0


class TestConvertDraftToFinal:
    """Tests for the _convert_draft_to_final function."""

    def test_convert_none(self):
        """Test converting None."""
        result = _convert_draft_to_final(None, SimpleModel)
        assert result is None

    def test_convert_primitive(self):
        """Test converting primitive values."""
        result = _convert_draft_to_final("test", SimpleModel)
        assert result == "test"

        result = _convert_draft_to_final(42, SimpleModel)
        assert result == 42

    def test_convert_list(self):
        """Test converting lists."""
        data = [{"name": "item1", "age": 10}, {"name": "item2", "age": 20}]
        result = _convert_draft_to_final(data, SimpleModel)

        assert isinstance(result, list)
        assert len(result) == 2
        assert all(isinstance(item, SimpleModel) for item in result)

    def test_convert_dict(self):
        """Test converting dictionaries."""
        data = {"name": "Test", "age": 25}
        result = _convert_draft_to_final(data, SimpleModel)

        assert isinstance(result, SimpleModel)
        assert result.name == "Test"
        assert result.age == 25

    def test_convert_dict_removes_id(self):
        """Test that id field is removed during conversion."""
        data = {"name": "Test", "age": 25, "id": "some-uuid"}
        result = _convert_draft_to_final(data, SimpleModel)

        assert isinstance(result, SimpleModel)
        assert result.name == "Test"
        assert result.age == 25
        assert not hasattr(result, "id")


class TestModelPatcher:
    """Tests for the ModelPatcher class."""

    def test_initialization(self):
        """Test ModelPatcher initialization."""
        patcher = ModelPatcher(SimpleModel)
        assert patcher.draft_class is not None
        assert patcher.instance is not None

    def test_apply_patch_simple(self):
        """Test applying a simple patch."""
        patcher = ModelPatcher(SimpleModel)

        patch_data = {"name": "Updated Name", "age": 30}
        patcher.apply_patch(patch_data)

        current_data = patcher.get_current_data()
        assert current_data["name"] == "Updated Name"
        assert current_data["age"] == 30

    def test_apply_patch_partial(self):
        """Test applying a partial patch."""
        patcher = ModelPatcher(SimpleModel)

        # Apply partial patch
        patcher.apply_patch({"name": "Test"})

        current_data = patcher.get_current_data()
        assert current_data["name"] == "Test"
        assert "age" not in current_data  # Not set yet

    def test_apply_patch_nested(self):
        """Test applying a nested patch."""
        patcher = ModelPatcher(User)

        # This would require setting up nested data, but let's test the structure
        patch_data = {"cv": {"skills": {"soft_skills": [], "hard_skills": [], "tools": []}}}
        patcher.apply_patch(patch_data)

        current_data = patcher.get_current_data()
        assert "cv" in current_data

    def test_get_schema(self):
        """Test getting JSON schema."""
        patcher = ModelPatcher(SimpleModel)
        schema = patcher.get_schema()

        assert isinstance(schema, dict)
        assert "properties" in schema

    def test_missing_fields(self):
        """Test getting missing fields."""
        patcher = ModelPatcher(SimpleModel)

        # No fields set
        errors = patcher.missing_fields()
        assert len(errors) > 0

        # Set required fields
        patcher.apply_patch({"name": "Test", "age": 25})
        errors = patcher.missing_fields()
        assert len(errors) == 0

    def test_to_final_success(self):
        """Test converting to final model when complete."""
        patcher = ModelPatcher(SimpleModel)
        patcher.apply_patch({"name": "Test", "age": 25})

        final_model = patcher.to_final()
        assert isinstance(final_model, SimpleModel)
        assert final_model.name == "Test"
        assert final_model.age == 25

    def test_to_final_failure(self):
        """Test converting to final model when incomplete."""
        patcher = ModelPatcher(SimpleModel)
        patcher.apply_patch({"name": "Test"})  # Missing age

        with pytest.raises(ValidationError):
            patcher.to_final()


class TestIntegrationWithUserModels:
    """Integration tests using the actual user models."""

    def test_patch_user_cv_skills(self):
        """Test patching User CV skills."""
        patcher = ModelPatcher(UserCV)

        # Create some test data
        soft_skill = {"name": "Communication", "score": 4}
        hard_skill = {"name": "Python", "score": 5}
        tool = {"name": "VS Code", "score": 4}
        language = {"name": "English", "level": "B2"}

        patch_data = {
            "skills": {
                "soft_skills": [soft_skill],
                "hard_skills": [hard_skill],
                "tools": [tool],
                "languages": [language]
            }
        }

        patcher.apply_patch(patch_data)

        current_data = patcher.get_current_data()
        assert len(current_data["skills"]["soft_skills"]) == 1
        assert current_data["skills"]["soft_skills"][0]["name"] == "Communication"

    def test_patch_user_with_nested_cv(self):
        """Test patching User model with nested CV."""
        patcher = ModelPatcher(User)

        # This is a complex nested patch
        patch_data = {
            "cv": {
                "skills": {
                    "soft_skills": [{"name": "Leadership"}],
                    "hard_skills": [{"name": "Python"}],
                    "tools": [{"name": "Git"}],
                    "languages": []
                }
            }
        }

        patcher.apply_patch(patch_data)

        current_data = patcher.get_current_data()
        assert "cv" in current_data
        assert "skills" in current_data["cv"]

    def test_draft_user_creation(self):
        """Test creating draft User model."""
        DraftUser = create_draft_model(User)

        # Should be able to create with partial data
        draft_user = DraftUser()
        assert draft_user.cv is None  # Optional in draft

    def test_draft_user_container(self):
        """Test creating draft User container."""
        DraftUserContainer = create_draft_container(User)

        container = DraftUserContainer()
        assert hasattr(container, "draft_id")
        assert hasattr(container, "cv")


# Convenience function tests
class TestConvenienceFunctions:
    """Tests for the convenience functions."""

    def test_create_draft_model_convenience(self):
        """Test the create_draft_model convenience function."""
        DraftModel = create_draft_model(SimpleModel)
        assert issubclass(DraftModel, BaseModel)

    def test_create_draft_container_convenience(self):
        """Test the create_draft_container convenience function."""
        DraftContainer = create_draft_container(SimpleModel)
        assert issubclass(DraftContainer, DraftContainerBase)

    def test_draft_factory_singleton(self):
        """Test that the module-level draft_factory is a singleton."""
        from data.pydantic.patcher import draft_factory
        assert isinstance(draft_factory, DraftFactory)