"""
Tests for core.session_logger — SessionLogger
================================================
Tests the JSON session logging system used by all 6 modules.
"""

import os
import sys
import json
import shutil
import tempfile
import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.session_logger import SessionLogger


@pytest.fixture
def temp_sessions_dir():
    """Create a temporary directory for test sessions."""
    d = tempfile.mkdtemp(prefix="test_sessions_")
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def logger(temp_sessions_dir):
    """Create a SessionLogger with a temp directory."""
    return SessionLogger(sessions_dir=temp_sessions_dir)


class TestSessionLogger:
    """Tests for SessionLogger."""

    def test_log_creates_json_file(self, logger, temp_sessions_dir):
        """Verify that log() creates a JSON file."""
        session_id = logger.log(
            child_id="child_001",
            module_name="memory_game",
            duration_seconds=120.5,
            metrics={"pairs_matched": 8, "total_flips": 20}
        )

        assert session_id is not None
        files = os.listdir(temp_sessions_dir)
        assert len(files) == 1
        assert files[0].endswith(".json")

    def test_log_schema_is_correct(self, logger, temp_sessions_dir):
        """Verify the JSON schema matches the specification."""
        logger.log(
            child_id="child_001",
            module_name="pose_matching",
            duration_seconds=180,
            metrics={"poses_attempted": 10, "threshold": 0.82}
        )

        files = os.listdir(temp_sessions_dir)
        filepath = os.path.join(temp_sessions_dir, files[0])

        with open(filepath, 'r') as f:
            data = json.load(f)

        # Check required fields
        assert "session_id" in data
        assert data["child_id"] == "child_001"
        assert data["module_name"] == "pose_matching"
        assert "date" in data
        assert data["duration_seconds"] == 180
        assert data["metrics"]["poses_attempted"] == 10
        assert data["metrics"]["threshold"] == 0.82

    def test_log_validates_module_name(self, logger):
        """Verify that invalid module names are rejected."""
        with pytest.raises(ValueError, match="Invalid module_name"):
            logger.log(
                child_id="child_001",
                module_name="invalid_module",
                duration_seconds=60,
                metrics={}
            )

    def test_log_validates_child_id(self, logger):
        """Verify that empty child_id is rejected."""
        with pytest.raises(ValueError, match="child_id cannot be empty"):
            logger.log(
                child_id="",
                module_name="memory_game",
                duration_seconds=60,
                metrics={}
            )

    def test_log_all_valid_modules(self, logger):
        """Verify all 6 module names are accepted."""
        for module in SessionLogger.VALID_MODULES:
            session_id = logger.log(
                child_id="test_child",
                module_name=module,
                duration_seconds=30,
                metrics={"test": True}
            )
            assert session_id is not None

    def test_get_sessions_returns_all(self, logger):
        """Verify get_sessions returns all logged sessions."""
        logger.log("c1", "memory_game", 60, {"score": 1})
        logger.log("c1", "reading", 90, {"score": 2})
        logger.log("c2", "memory_game", 45, {"score": 3})

        all_sessions = logger.get_sessions()
        assert len(all_sessions) == 3

    def test_get_sessions_filter_by_child(self, logger):
        """Verify filtering sessions by child_id."""
        logger.log("c1", "memory_game", 60, {})
        logger.log("c2", "reading", 90, {})
        logger.log("c1", "pose_matching", 45, {})

        c1_sessions = logger.get_sessions(child_id="c1")
        assert len(c1_sessions) == 2
        assert all(s["child_id"] == "c1" for s in c1_sessions)

    def test_get_sessions_filter_by_module(self, logger):
        """Verify filtering sessions by module_name."""
        logger.log("c1", "memory_game", 60, {})
        logger.log("c1", "reading", 90, {})
        logger.log("c2", "memory_game", 45, {})

        memory_sessions = logger.get_sessions(module_name="memory_game")
        assert len(memory_sessions) == 2
        assert all(s["module_name"] == "memory_game" for s in memory_sessions)

    def test_get_session_count(self, logger):
        """Verify session counting."""
        logger.log("c1", "memory_game", 60, {})
        logger.log("c1", "memory_game", 30, {})
        logger.log("c1", "reading", 45, {})

        assert logger.get_session_count("c1") == 3
        assert logger.get_session_count("c1", "memory_game") == 2
        assert logger.get_session_count("c2") == 0

    def test_duration_is_rounded(self, logger, temp_sessions_dir):
        """Verify duration is rounded to 2 decimal places."""
        logger.log("c1", "reading", 123.456789, {})

        files = os.listdir(temp_sessions_dir)
        with open(os.path.join(temp_sessions_dir, files[0]), 'r') as f:
            data = json.load(f)

        assert data["duration_seconds"] == 123.46
