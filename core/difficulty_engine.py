# core/difficulty_engine.py
"""
Adaptive Difficulty Engine
===========================
Tracks difficulty level (1-10) per child per module.
Uses asymmetric adjustment: up 0.5 after 3 correct in a row,
down 1.0 after 2 wrong in a row (struggling children need
immediate help; succeeding children should be challenged gradually).

Usage:
    engine = DifficultyEngine()
    level = engine.get_level("child_001", "grab_sort")
    engine.record_correct("child_001", "grab_sort")
    engine.record_wrong("child_001", "grab_sort")
"""

import json
import os

# Resolve paths relative to project root
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_STORAGE = os.path.join(_PROJECT_ROOT, "data", "difficulty_state.json")


class DifficultyEngine:

    STARTING_LEVEL     = 3.0
    MAX_LEVEL          = 10.0
    MIN_LEVEL          = 1.0
    STEP_UP            = 0.5   # increase after 3 correct in a row
    STEP_DOWN          = 1.0   # decrease after 2 wrong in a row
    STREAK_UP_NEEDED   = 3     # correct streak needed to go up
    STREAK_DOWN_NEEDED = 2     # wrong streak needed to go down

    def __init__(self, storage_path=None):
        self.storage_path = storage_path or _DEFAULT_STORAGE
        self.state = self._load()

    def _load(self):
        """Load persisted state, or start with empty dict."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def _save(self):
        """Persist state to JSON."""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def _key(self, child_id, module_name):
        """Each child + module combination gets its own entry.
        Example key: 'child_001__grab_sort'
        """
        return f"{child_id}__{module_name}"

    def _get_entry(self, child_id, module_name):
        """Get or create the state entry for a child+module pair."""
        key = self._key(child_id, module_name)
        if key not in self.state:
            self.state[key] = {
                "level":          self.STARTING_LEVEL,
                "correct_streak": 0,
                "wrong_streak":   0,
                "history":        []
            }
        return self.state[key]

    def get_level(self, child_id, module_name):
        """Get current difficulty level. Call at the START of a session."""
        entry = self._get_entry(child_id, module_name)
        return entry["level"]

    def record_correct(self, child_id, module_name):
        """Call every time the child gets an answer RIGHT."""
        entry = self._get_entry(child_id, module_name)
        entry["correct_streak"] += 1
        entry["wrong_streak"]    = 0   # reset wrong streak

        if entry["correct_streak"] >= self.STREAK_UP_NEEDED:
            old_level = entry["level"]
            entry["level"] = min(
                self.MAX_LEVEL,
                entry["level"] + self.STEP_UP
            )
            entry["correct_streak"] = 0   # reset after adjustment
            entry["history"].append({
                "change": "up",
                "from":   old_level,
                "to":     entry["level"]
            })
            print(f"[Difficulty] {child_id} / {module_name}: "
                  f"Level UP {old_level} -> {entry['level']}")

        self._save()

    def record_wrong(self, child_id, module_name):
        """Call every time the child gets an answer WRONG."""
        entry = self._get_entry(child_id, module_name)
        entry["wrong_streak"]    += 1
        entry["correct_streak"]   = 0   # reset correct streak

        if entry["wrong_streak"] >= self.STREAK_DOWN_NEEDED:
            old_level = entry["level"]
            entry["level"] = max(
                self.MIN_LEVEL,
                entry["level"] - self.STEP_DOWN
            )
            entry["wrong_streak"] = 0   # reset after adjustment
            entry["history"].append({
                "change": "down",
                "from":   old_level,
                "to":     entry["level"]
            })
            print(f"[Difficulty] {child_id} / {module_name}: "
                  f"Level DOWN {old_level} -> {entry['level']}")

        self._save()

    def get_history(self, child_id, module_name):
        """Return the list of difficulty change events."""
        return self._get_entry(child_id, module_name)["history"]
