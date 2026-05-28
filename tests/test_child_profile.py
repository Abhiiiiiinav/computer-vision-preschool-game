"""
Tests for core.child_profile — ChildProfile & ChildProfileManager
===================================================================
Tests the child profile management system.
"""

import os
import sys
import json
import shutil
import tempfile
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.child_profile import ChildProfileManager, ChildProfile, AVATAR_COLOURS


@pytest.fixture
def temp_profiles_path():
    """Create a temporary file path for test profiles."""
    d = tempfile.mkdtemp(prefix="test_profiles_")
    path = os.path.join(d, "profiles.json")
    yield path
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def manager(temp_profiles_path):
    """Create a ChildProfileManager with a temp file."""
    return ChildProfileManager(profiles_path=temp_profiles_path)


class TestChildProfile:
    """Tests for the ChildProfile data model."""

    def test_to_dict_roundtrip(self):
        """Verify serialization/deserialization preserves data."""
        profile = ChildProfile(
            child_id="abc123",
            name="Aanya",
            age=5,
            avatar_colour="#FF6B9D",
            session_ids=["sess1", "sess2"],
            badges=["first_steps"],
            total_xp=150,
        )

        data = profile.to_dict()
        restored = ChildProfile.from_dict(data)

        assert restored.child_id == "abc123"
        assert restored.name == "Aanya"
        assert restored.age == 5
        assert restored.avatar_colour == "#FF6B9D"
        assert restored.session_ids == ["sess1", "sess2"]
        assert restored.badges == ["first_steps"]
        assert restored.total_xp == 150

    def test_get_initials_two_names(self):
        """Verify initials from first and last name."""
        p = ChildProfile("id", "Aanya Sharma", 5, "#000")
        assert p.get_initials() == "AS"

    def test_get_initials_single_name(self):
        """Verify initial from single name."""
        p = ChildProfile("id", "Rohan", 6, "#000")
        assert p.get_initials() == "R"

    def test_add_session(self):
        """Verify adding a session ID."""
        p = ChildProfile("id", "Test", 4, "#000")
        p.add_session("session_123")
        assert "session_123" in p.session_ids


class TestChildProfileManager:
    """Tests for the ChildProfileManager."""

    def test_add_child_creates_profile(self, manager):
        """Verify adding a child creates a profile."""
        child_id = manager.add_child("Aanya", 5)
        assert child_id is not None

        profile = manager.get_child(child_id)
        assert profile is not None
        assert profile.name == "Aanya"
        assert profile.age == 5

    def test_add_child_assigns_colour(self, manager):
        """Verify auto-assigned avatar colour."""
        child_id = manager.add_child("Test", 4)
        profile = manager.get_child(child_id)
        assert profile.avatar_colour in AVATAR_COLOURS

    def test_add_child_custom_colour(self, manager):
        """Verify custom avatar colour."""
        child_id = manager.add_child("Test", 4, avatar_colour="#ABC123")
        profile = manager.get_child(child_id)
        assert profile.avatar_colour == "#ABC123"

    def test_add_child_validates_name(self, manager):
        """Verify empty name is rejected."""
        with pytest.raises(ValueError, match="cannot be empty"):
            manager.add_child("", 5)

    def test_add_child_validates_age_range(self, manager):
        """Verify age out of range is rejected."""
        with pytest.raises(ValueError, match="out of range"):
            manager.add_child("Test", 15)

        with pytest.raises(ValueError, match="out of range"):
            manager.add_child("Test", 1)

    def test_get_all_children_sorted(self, manager):
        """Verify children are returned sorted by name."""
        manager.add_child("Charlie", 6)
        manager.add_child("Alice", 4)
        manager.add_child("Bob", 5)

        children = manager.get_all_children()
        names = [c.name for c in children]
        assert names == ["Alice", "Bob", "Charlie"]

    def test_remove_child(self, manager):
        """Verify removing a child."""
        child_id = manager.add_child("Test", 5)
        assert manager.remove_child(child_id) is True
        assert manager.get_child(child_id) is None

    def test_remove_nonexistent_child(self, manager):
        """Verify removing a non-existent child returns False."""
        assert manager.remove_child("nonexistent") is False

    def test_add_session_to_child(self, manager):
        """Verify recording a session in child's profile."""
        child_id = manager.add_child("Test", 5)
        result = manager.add_session_to_child(child_id, "session_abc")

        assert result is True
        profile = manager.get_child(child_id)
        assert "session_abc" in profile.session_ids

    def test_persistence_across_instances(self, temp_profiles_path):
        """Verify profiles survive between manager instances."""
        # Create manager and add child
        mgr1 = ChildProfileManager(profiles_path=temp_profiles_path)
        child_id = mgr1.add_child("Persistent", 5)

        # Create new manager from same file
        mgr2 = ChildProfileManager(profiles_path=temp_profiles_path)
        profile = mgr2.get_child(child_id)

        assert profile is not None
        assert profile.name == "Persistent"

    def test_json_file_format(self, manager, temp_profiles_path):
        """Verify the JSON file has correct structure."""
        manager.add_child("Test", 5)

        with open(temp_profiles_path, 'r') as f:
            data = json.load(f)

        assert "children" in data
        assert "last_updated" in data
        assert len(data["children"]) == 1
        assert data["children"][0]["name"] == "Test"
