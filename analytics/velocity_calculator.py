# analytics/velocity_calculator.py
"""
Growth Velocity Calculator
============================
Loads session data for a child, extracts performance scores,
and calculates learning velocity (improvement per session)
using linear regression.

Adapted to actual session data format:
  - Sessions use "module_name" not "module"
  - Grab sort: "accuracy" field
  - Memory: "pairs_found" / "num_pairs"  (or fallback to "accuracy")
  - Pose matching: "poses_matched" / "poses_attempted"
  - Empathy: "accuracy" field
  - Reading: "words_completed" / "total_attempts" (or fallback to "accuracy")

Usage:
    from analytics.velocity_calculator import get_all_velocities
    data = get_all_velocities("child_001")
"""

import json
import os
import sys

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

_DEFAULT_SESSIONS = os.path.join(_PROJECT_ROOT, "data", "sessions")


def load_sessions(child_id, module_name, sessions_dir=None):
    """Load all sessions for one child in one module, sorted by date."""
    sessions_dir = sessions_dir or _DEFAULT_SESSIONS
    sessions = []
    if not os.path.exists(sessions_dir):
        return sessions

    for fname in sorted(os.listdir(sessions_dir)):
        if not fname.endswith(".json"):
            continue
        if child_id not in fname:
            continue
        try:
            filepath = os.path.join(sessions_dir, fname)
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
            # Verify both child_id and module_name
            if data.get("child_id") == child_id and data.get("module_name") == module_name:
                sessions.append(data)
        except (json.JSONDecodeError, IOError):
            continue

    # Sort by date
    sessions.sort(key=lambda s: s.get("date", ""))
    return sessions


def extract_score_series(sessions, module_name):
    """
    For each session, extract the single most important performance number.
    Returns a list of floats between 0 and 100.
    """
    scores = []

    for s in sessions:
        m = s.get("metrics", {})

        if module_name == "grab_sort":
            # Your data uses "accuracy" (0-100)
            scores.append(m.get("accuracy", 0))

        elif module_name == "memory_game":
            # Your data uses "pairs_found" and "accuracy"
            acc = m.get("accuracy", 0)
            if acc:
                scores.append(acc)
            else:
                pairs = m.get("pairs_found", 0)
                total = m.get("num_pairs", 6)
                scores.append(round(pairs / max(1, total) * 100, 1))

        elif module_name == "pose_matching":
            # Your data uses "poses_matched" and "poses_attempted"
            matched = m.get("poses_matched", 0)
            attempted = m.get("poses_attempted", 5)
            if attempted > 0:
                scores.append(round(matched / max(1, attempted) * 100, 1))
            else:
                scores.append(m.get("accuracy", 0))

        elif module_name == "empathy_training":
            # Your data uses "accuracy"
            scores.append(m.get("accuracy", 0))

        elif module_name == "reading":
            # Your data uses "words_completed", "total_attempts", "accuracy"
            acc = m.get("accuracy", 0)
            if acc:
                scores.append(acc)
            else:
                correct = m.get("words_completed", 0)
                shown = m.get("total_attempts", 10)
                scores.append(round(correct / max(1, shown) * 100, 1))

    return scores


def calculate_velocity(scores):
    """
    Velocity = average improvement per session.
    Uses simple linear regression slope.
    Returns points per session (can be negative if declining).
    Requires at least 2 sessions.
    """
    n = len(scores)
    if n < 2:
        return 0.0

    x = list(range(n))
    sx  = sum(x)
    sy  = sum(scores)
    sxy = sum(xi * yi for xi, yi in zip(x, scores))
    sxx = sum(xi * xi for xi in x)

    denom = n * sxx - sx * sx
    if denom == 0:
        return 0.0

    slope = (n * sxy - sx * sy) / denom
    return round(slope, 3)


def project_milestone_date(current_score, velocity, target_score=80):
    """
    Estimate how many more sessions until the child hits target_score.
    """
    if current_score >= target_score:
        return "Already achieved!"
    if velocity <= 0:
        return "Not enough improvement yet"

    sessions_needed = (target_score - current_score) / velocity
    return f"~{round(sessions_needed)} more sessions"


def get_all_velocities(child_id, sessions_dir=None):
    """
    Calculate velocity for all 5 modules for one child.
    Returns a dictionary of module_name -> velocity data.
    """
    modules = ["grab_sort", "memory_game", "pose_matching", "empathy_training", "reading"]
    result  = {}

    for module in modules:
        sessions = load_sessions(child_id, module, sessions_dir)
        scores   = extract_score_series(sessions, module)
        velocity = calculate_velocity(scores)

        current_score = scores[-1] if scores else 0
        projection    = project_milestone_date(current_score, velocity)

        result[module] = {
            "sessions":      len(sessions),
            "scores":        scores,
            "velocity":      velocity,
            "current_score": current_score,
            "projection":    projection,
            "trend":         "improving" if velocity > 0.5
                             else ("declining" if velocity < -0.5
                             else "stable"),
        }

    return result
