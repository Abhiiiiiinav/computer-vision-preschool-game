"""
SessionLogger — Unified Session Logging for All Modules
=========================================================
Every module calls SessionLogger.log() at the end of a session.
Writes one JSON file per session to /data/sessions/.

Enhanced Schema (v2):
{
    "session_id": "uuid-string",
    "child_id": "uuid-string",
    "module_name": "pose_matching",
    "date": "2026-03-20T11:00:00",
    "duration_seconds": 180,
    "score": 85,
    "accuracy": 0.85,
    "rounds_played": 10,
    "module_extras": { ... },  # module-specific metrics (see session_schema.py)
    "question_attempts": [ ... ]  # optional detailed question data
}

Usage:
    from core.session_logger import SessionLogger
    logger = SessionLogger()
    session_id = logger.log(
        child_id="child_001",
        module_name="pose_matching",
        duration_seconds=180,
        score=85,
        accuracy=0.85,
        rounds_played=10,
        module_extras={"poses_attempted": 10, "poses_matched": 7}
    )
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List

try:
    from core.session_schema import validate_module_extras, MODULE_EXTRAS_SCHEMA
except ImportError:
    # Fallback if session_schema not available
    def validate_module_extras(module_name: str, extras: Dict[str, Any]) -> bool:
        return True
    MODULE_EXTRAS_SCHEMA = {}


# Base directory for session data
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SESSIONS_DIR = os.path.join(DATA_DIR, "sessions")


class SessionLogger:
    """Logs game sessions as JSON files with a consistent schema."""

    # Valid module names for validation
    VALID_MODULES = [
        "ball_tracking",
        "pose_matching",
        "empathy_training",
        "memory_game",
        "reading",
        "grab_sort",
        "whos_that",
    ]

    def __init__(self, sessions_dir: Optional[str] = None):
        """Initialize the session logger.

        Args:
            sessions_dir: Custom directory for session files. Defaults to /data/sessions/.
        """
        self.sessions_dir = sessions_dir or SESSIONS_DIR
        os.makedirs(self.sessions_dir, exist_ok=True)

    def log(
        self,
        child_id: str,
        module_name: str,
        duration_seconds: float,
        score: int = 0,
        accuracy: float = 0.0,
        rounds_played: int = 0,
        module_extras: Optional[Dict[str, Any]] = None,
        question_attempts: Optional[List[Dict[str, Any]]] = None,
        metrics: Optional[Dict[str, Any]] = None,  # Legacy support
    ) -> str:
        """Log a completed session with enhanced metrics.

        Args:
            child_id: Unique identifier of the child who played.
            module_name: Name of the module played.
            duration_seconds: How long the session lasted.
            score: Total score achieved (0-100 typical).
            accuracy: Accuracy rate (0.0 to 1.0).
            rounds_played: Number of questions/rounds completed.
            module_extras: Module-specific metrics (see session_schema.py).
            question_attempts: Optional list of individual question attempts.
            metrics: Legacy parameter for backward compatibility.

        Returns:
            The session ID (UUID string) for reference.

        Raises:
            ValueError: If module_name is not in VALID_MODULES.
            ValueError: If child_id is empty.
        """
        if not child_id:
            raise ValueError("child_id cannot be empty")

        if module_name not in self.VALID_MODULES:
            raise ValueError(
                f"Invalid module_name '{module_name}'. "
                f"Must be one of: {', '.join(self.VALID_MODULES)}"
            )

        # Handle legacy metrics parameter
        if metrics and not module_extras:
            module_extras = metrics
            print("[SessionLogger] Warning: 'metrics' parameter is deprecated, use 'module_extras'")

        if module_extras is None:
            module_extras = {}

        # Extract values from module_extras/metrics if top-level values are default/empty
        _extras = module_extras or {}
        _nested_metrics = _extras.get("metrics", {}) if isinstance(_extras, dict) else {}

        if score == 0:
            score = _extras.get("score", _nested_metrics.get("score", 0))

        if accuracy == 0.0:
            accuracy = _extras.get("accuracy", _nested_metrics.get("accuracy", 0.0))

        if rounds_played == 0:
            rounds_played = (
                _extras.get("rounds_played", 0)
                or _extras.get("rounds", 0)
                or _extras.get("total_attempts", 0)
                or _nested_metrics.get("rounds_played", 0)
                or _nested_metrics.get("rounds", 0)
                or _nested_metrics.get("total_attempts", 0)
                or 0
            )

        # Normalize accuracy: Ensure it's stored as a fraction (0.0 to 1.0) in the JSON log
        norm_accuracy = accuracy
        if norm_accuracy > 1.0:
            norm_accuracy = norm_accuracy / 100.0

        # Validate module_extras structure
        if module_extras and not validate_module_extras(module_name, module_extras):
            print(f"[SessionLogger] Warning: module_extras validation failed for {module_name}")

        session_id = str(uuid.uuid4())
        now = datetime.now()

        session_data = {
            "session_id": session_id,
            "child_id": child_id,
            "module_name": module_name,
            "date": now.isoformat(),
            "duration_seconds": round(duration_seconds, 2),
            "score": score,
            "accuracy": round(norm_accuracy, 4),
            "rounds_played": rounds_played,
            "module_extras": module_extras,
            "metrics": module_extras,  # Maintain backwards compatibility for older tests and parsers
        }

        # Add question attempts if provided
        if question_attempts:
            session_data["question_attempts"] = question_attempts

        # Filename includes UUID to prevent collisions
        timestamp_str = now.strftime("%Y%m%d_%H%M%S")
        short_id = session_id[:8]
        filename = f"session_{module_name}_{child_id}_{timestamp_str}_{short_id}.json"
        filepath = os.path.join(self.sessions_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)

        print(f"[SessionLogger] Session saved: {filename}")
        print(f"[SessionLogger] Score: {score}, Accuracy: {norm_accuracy:.1%}, Rounds: {rounds_played}")

        # ── Dual-write to MySQL database ──
        try:
            from dashboard.database import get_db
            db = get_db()

            # Normalize accuracy to percentage (0-100)
            acc_pct = norm_accuracy * 100

            # Extract max_streak from module_extras
            _extras_dict = module_extras or {}
            _metrics_dict = _extras_dict.get("metrics", {}) if isinstance(_extras_dict, dict) else {}
            max_streak = (
                _extras_dict.get("max_streak", 0)
                if isinstance(_extras_dict, dict) else 0
            ) or (
                _extras_dict.get("streak", 0)
                if isinstance(_extras_dict, dict) else 0
            ) or (
                _metrics_dict.get("max_streak", 0)
                if isinstance(_metrics_dict, dict) else 0
            ) or (
                _metrics_dict.get("streak", 0)
                if isinstance(_metrics_dict, dict) else 0
            ) or 0

            # Compute speed (seconds per round)
            speed = round(duration_seconds / max(1, rounds_played), 2)

            db.insert_session(
                session_id=session_id,
                module_id=module_name,
                player_id=child_id,
                score=score,
                max_streak=int(max_streak),
                accuracy=round(acc_pct, 1),
                speed=speed,
                played_at=now.isoformat(),
                duration=duration_seconds,
                rounds=rounds_played,
            )
            print(f"[SessionLogger] Session also saved to MySQL database")
        except Exception as e:
            print(f"[SessionLogger] MySQL write warning (non-fatal): {e}")

        return session_id

    def get_sessions(
        self,
        child_id: Optional[str] = None,
        module_name: Optional[str] = None,
    ) -> list:
        """Load session data, optionally filtered by child and/or module.

        Args:
            child_id: Filter by child ID (None = all children).
            module_name: Filter by module name (None = all modules).

        Returns:
            List of session dictionaries, sorted by date (newest first).
        """
        sessions = []

        if not os.path.exists(self.sessions_dir):
            return sessions

        for filename in os.listdir(self.sessions_dir):
            if not filename.endswith('.json'):
                continue

            filepath = os.path.join(self.sessions_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # Apply filters
                if child_id and data.get("child_id") != child_id:
                    continue
                if module_name and data.get("module_name") != module_name:
                    continue

                sessions.append(data)
            except (json.JSONDecodeError, KeyError) as e:
                print(f"[SessionLogger] Warning: Skipping corrupt file {filename}: {e}")
                continue

        # Sort by date, newest first
        sessions.sort(key=lambda s: s.get("date", ""), reverse=True)
        return sessions

    def get_session_count(self, child_id: str, module_name: Optional[str] = None) -> int:
        """Get the number of sessions for a child, optionally in a specific module."""
        return len(self.get_sessions(child_id=child_id, module_name=module_name))
