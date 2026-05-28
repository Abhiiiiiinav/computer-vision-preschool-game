"""
Data Bridge — Aggregation Layer for Streamlit Dashboard
=========================================================
Bridges the existing core/ and analytics/ modules to provide
clean, cached data for the Streamlit dashboard.

Reads from:
  - data/school_data.json (student profiles via ProfileManager)
  - data/profiles.json (legacy fallback via ChildProfileManager)
  - data/sessions/*.json (session logs)
  - core/session_logger.py
  - analytics/session_analytics.py, analytics/analytics_engine.py
  - analytics/velocity_calculator.py
"""

import os
import sys
import json
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Any, Optional

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ProfileManager (reads school_data.json — future canonical source)
# NOTE: school_data.json students have different IDs than session files,
#       so we use ChildProfileManager by default until data migration is done.
try:
    from core.profile_manager import ProfileManager
    HAS_PROFILE_MANAGER = True
except ImportError:
    HAS_PROFILE_MANAGER = False

# Primary: ChildProfileManager (reads profiles.json — matches session file IDs)
from core.child_profile import ChildProfileManager
from core.session_logger import SessionLogger
from analytics.session_analytics import SessionAnalytics

# Optional imports — degrade gracefully
try:
    from analytics.analytics_engine import AnalyticsEngine
    HAS_ANALYTICS_ENGINE = True
except ImportError:
    HAS_ANALYTICS_ENGINE = False

try:
    from analytics.velocity_calculator import get_all_velocities
    HAS_VELOCITY = True
except ImportError:
    HAS_VELOCITY = False

try:
    from core.difficulty_engine import DifficultyEngine
    HAS_DIFFICULTY = True
except ImportError:
    HAS_DIFFICULTY = False

try:
    from dashboard.database import get_db
    HAS_DB = True
except ImportError:
    HAS_DB = False


# ═══════════════════════════════════════════════════════════════
# MODULE DISPLAY INFO
# ═══════════════════════════════════════════════════════════════

MODULE_INFO = {
    "ball_tracking":    {"name": "Ball Tracking",    "color": "#2196F3", "icon": "[BT]"},
    "grab_sort":        {"name": "Grab & Sort",      "color": "#9C27B0", "icon": "[GS]"},
    "reading":          {"name": "Reading",           "color": "#4CAF50", "icon": "[RD]"},
    "empathy_training": {"name": "Empathy Training",  "color": "#E91E63", "icon": "[EM]"},
    "whos_that":        {"name": "Who's That?",       "color": "#FF9800", "icon": "[WT]"},
    "shape_matching":   {"name": "Shape Matching",    "color": "#00BCD4", "icon": "[SM]"},
    "memory_game":      {"name": "Memory Game",       "color": "#673AB7", "icon": "[MG]"},
}


# ═══════════════════════════════════════════════════════════════
# CACHED SINGLETONS — avoid re-instantiating per call
# ═══════════════════════════════════════════════════════════════

_profile_manager = None
_session_logger = None
_session_analytics = None
_analytics_engine = None
_difficulty_engine = None


def _get_profile_manager():
    """Get cached profile manager — uses ChildProfileManager (profiles.json).
    
    ChildProfileManager is used because session files are keyed to its IDs
    (e.g. 96ec23bc, 909be94e). ProfileManager (school_data.json) uses
    different IDs (student_d1b0184b) that don't match session data.
    """
    global _profile_manager
    if _profile_manager is None:
        _profile_manager = ChildProfileManager()
    return _profile_manager


def _is_new_profile_manager() -> bool:
    """Check if we are using the new ProfileManager (dict-based)."""
    return HAS_PROFILE_MANAGER and isinstance(_get_profile_manager(), ProfileManager)


def _get_session_logger() -> SessionLogger:
    global _session_logger
    if _session_logger is None:
        _session_logger = SessionLogger()
    return _session_logger


def _get_session_analytics() -> SessionAnalytics:
    global _session_analytics
    if _session_analytics is None:
        _session_analytics = SessionAnalytics()
    return _session_analytics


def _get_analytics_engine():
    """Get or create the cached AnalyticsEngine singleton."""
    global _analytics_engine
    if _analytics_engine is None and HAS_ANALYTICS_ENGINE:
        try:
            _analytics_engine = AnalyticsEngine()
        except Exception:
            pass
    return _analytics_engine


def _get_difficulty_engine():
    """Get or create the cached DifficultyEngine singleton."""
    global _difficulty_engine
    if _difficulty_engine is None and HAS_DIFFICULTY:
        try:
            _difficulty_engine = DifficultyEngine()
        except Exception:
            pass
    return _difficulty_engine


def get_module_display_name(module_key: str) -> str:
    """Get human-readable module name."""
    return MODULE_INFO.get(module_key, {}).get("name", module_key.replace("_", " ").title())


def get_module_color(module_key: str) -> str:
    """Get module's theme color."""
    return MODULE_INFO.get(module_key, {}).get("color", "#9E9E9E")


def _extract_accuracy(session: Dict) -> float:
    """Extract accuracy from a session, handling all schema variants.
    
    Returns accuracy as a percentage (0-100).
    Handles:
      - Top-level 'accuracy' field (decimal 0.0-1.0 in new schema)
      - 'metrics.accuracy' (percentage 0-100 in old schema)
      - 'module_extras.accuracy' (percentage 0-100)
      - 'module_extras.metrics.accuracy' (nested)
    """
    if not isinstance(session, dict):
        return 0.0

    candidates = []
    
    # 1. Check module_extras
    extras = session.get("module_extras", {})
    if isinstance(extras, dict):
        if "accuracy" in extras and extras["accuracy"] is not None:
            candidates.append(extras["accuracy"])
        nested_metrics = extras.get("metrics", {})
        if isinstance(nested_metrics, dict) and "accuracy" in nested_metrics and nested_metrics["accuracy"] is not None:
            candidates.append(nested_metrics["accuracy"])
            
    # 2. Check metrics dict
    metrics = session.get("metrics", {})
    if isinstance(metrics, dict) and "accuracy" in metrics and metrics["accuracy"] is not None:
        candidates.append(metrics["accuracy"])
        
    # 3. Check top-level 'accuracy'
    if "accuracy" in session and session["accuracy"] is not None:
        candidates.append(session["accuracy"])

    # Try to find a non-zero candidate first
    for raw_acc in candidates:
        try:
            acc = float(raw_acc)
            if acc != 0.0:
                if 0.0 < acc <= 1.0:
                    return acc * 100.0
                return min(acc, 100.0)
        except (ValueError, TypeError):
            continue
            
    # Fallback to zero if all candidates were zero
    for raw_acc in candidates:
        try:
            acc = float(raw_acc)
            if acc == 0.0:
                return 0.0
        except (ValueError, TypeError):
            continue

    return 0.0


# ═══════════════════════════════════════════════════════════════
# STUDENT DATA
# ═══════════════════════════════════════════════════════════════

def get_all_students() -> List[Dict[str, Any]]:
    """Get all student profiles with basic info.
    
    Works with both ProfileManager (dict-based, school_data.json)
    and ChildProfileManager (object-based, profiles.json).
    """
    pm = _get_profile_manager()
    children = pm.get_all_children()
    result = []
    for c in children:
        if isinstance(c, dict):
            # ProfileManager returns raw dicts from school_data.json
            total_sessions = c.get("summary", {}).get("total_sessions", 0)
            result.append({
                "child_id": c.get("student_id", c.get("child_id", "")),
                "name": c.get("name", "Unknown"),
                "age": c.get("age", 0),
                "avatar_colour": c.get("avatar_color", c.get("avatar_colour", "#9E9E9E")),
                "total_sessions": total_sessions,
                "total_xp": c.get("total_xp", 0),
                "created_date": c.get("enrolled_date", c.get("created_date", "unknown")),
            })
        else:
            # ChildProfileManager returns ChildProfile objects
            result.append({
                "child_id": c.child_id,
                "name": c.name,
                "age": c.age,
                "avatar_colour": getattr(c, "avatar_colour", "#9E9E9E"),
                "total_sessions": len(getattr(c, "session_ids", [])),
                "total_xp": getattr(c, "total_xp", 0),
                "created_date": getattr(c, "created_date", "unknown"),
            })
    return result


def get_student_dashboard_data(child_id: str) -> Dict[str, Any]:
    """Get complete dashboard data for a single student.
    
    Returns a dictionary with all metrics needed for the dashboard:
    - profile: Basic student info
    - engagement: Session counts, duration, frequency
    - accuracy: Overall and per-module accuracy
    - speed: Time per question, fast-wrong rate
    - patterns: Weakest modules, confusion matrices
    - sessions_timeline: List of sessions with dates and scores
    - velocity: Learning velocity per module (if available)
    - predictive: Risk signals and predictions (if available)
    - difficulty: Current difficulty levels per module (if available)
    """
    # Load profile
    pm = _get_profile_manager()
    profile_raw = pm.get_child(child_id)
    if not profile_raw:
        return {"error": f"Student {child_id} not found"}

    # Normalize profile to dict regardless of source type
    if isinstance(profile_raw, dict):
        profile_dict = {
            "child_id": profile_raw.get("student_id", profile_raw.get("child_id", child_id)),
            "name": profile_raw.get("name", "Unknown"),
            "age": profile_raw.get("age", 0),
            "avatar_colour": profile_raw.get("avatar_color", profile_raw.get("avatar_colour", "#9E9E9E")),
            "total_xp": profile_raw.get("total_xp", 0),
            "badges": profile_raw.get("achievements", profile_raw.get("badges", [])),
            "created_date": profile_raw.get("enrolled_date", profile_raw.get("created_date", "unknown")),
        }
    else:
        # ChildProfile object
        profile_dict = {
            "child_id": profile_raw.child_id,
            "name": profile_raw.name,
            "age": profile_raw.age,
            "avatar_colour": getattr(profile_raw, "avatar_colour", "#9E9E9E"),
            "total_xp": getattr(profile_raw, "total_xp", 0),
            "badges": getattr(profile_raw, "badges", []),
            "created_date": getattr(profile_raw, "created_date", "unknown"),
        }

    # Load analytics (reuse cached instances)
    sa = _get_session_analytics()

    # Core metrics
    engagement = sa.get_engagement_metrics(child_id)
    accuracy = sa.get_accuracy_metrics(child_id)
    speed = sa.get_speed_metrics(child_id)
    patterns = sa.get_pattern_metrics(child_id)

    # Sessions timeline (for charts)
    logger = _get_session_logger()
    all_sessions = logger.get_sessions(child_id=child_id)
    
    sessions_timeline = []
    for s in all_sessions:
        acc = _extract_accuracy(s)
        
        sessions_timeline.append({
            "date": s.get("date", ""),
            "module": get_module_display_name(s.get("module_name", "")),
            "module_key": s.get("module_name", ""),
            "score": s.get("score", 0),
            "accuracy": round(acc, 1),
            "duration_seconds": s.get("duration_seconds", 0),
            "rounds_played": s.get("rounds_played", 0),
        })

    # Sort chronologically for timeline charts
    sessions_timeline.sort(key=lambda x: x["date"])

    # Velocity data (optional)
    velocity = {}
    if HAS_VELOCITY:
        try:
            velocity = get_all_velocities(child_id)
        except Exception:
            velocity = {}

    # Predictive signals (optional — use cached engine)
    predictive = {}
    engine = _get_analytics_engine()
    if engine is not None:
        try:
            predictive = engine.compute_predictive_signals(child_id)
        except Exception:
            predictive = {}

    # Difficulty levels (optional — use cached engine)
    difficulty = {}
    de = _get_difficulty_engine()
    if de is not None:
        try:
            for module_key in MODULE_INFO:
                level = de.get_level(child_id, module_key)
                history = de.get_history(child_id, module_key)
                difficulty[module_key] = {
                    "level": level,
                    "history": history,
                }
        except Exception:
            difficulty = {}

    # Compute additional derived metrics
    # Learning streak (consecutive days with sessions)
    streak = _compute_learning_streak(all_sessions)
    
    # Sessions per module count for donut chart
    module_session_counts = defaultdict(int)
    module_total_time = defaultdict(float)
    for s in all_sessions:
        mod = s.get("module_name", "unknown")
        module_session_counts[mod] += 1
        module_total_time[mod] += s.get("duration_seconds", 0)

    return {
        "profile": profile_dict,
        "engagement": engagement,
        "accuracy": accuracy,
        "speed": speed,
        "patterns": patterns,
        "sessions_timeline": sessions_timeline,
        "velocity": velocity,
        "predictive": predictive,
        "difficulty": difficulty,
        "streak": streak,
        "module_session_counts": dict(module_session_counts),
        "module_total_time": {k: round(v / 60, 1) for k, v in module_total_time.items()},
    }



def _compute_learning_streak(sessions: List[Dict]) -> int:
    """Compute consecutive days with at least one session (current streak)."""
    if not sessions:
        return 0

    # Get unique dates (as date objects)
    dates_set = set()
    for s in sessions:
        date_str = s.get("date", "")
        if date_str:
            try:
                dt = datetime.fromisoformat(date_str)
                dates_set.add(dt.date())
            except (ValueError, TypeError):
                continue

    if not dates_set:
        return 0

    # Count streak backwards from today
    today = datetime.now().date()
    streak = 0
    current = today
    
    while current in dates_set:
        streak += 1
        current -= timedelta(days=1)

    return streak


def get_class_overview() -> Dict[str, Any]:
    """Get aggregated data across all students for class overview."""
    students = get_all_students()
    child_ids = [s["child_id"] for s in students]

    if HAS_ANALYTICS_ENGINE:
        try:
            engine = AnalyticsEngine()
            aggregates = engine.compute_class_aggregates(child_ids)
            return {
                "students": students,
                "aggregates": aggregates,
            }
        except Exception:
            pass

    # Fallback: basic aggregation
    return {
        "students": students,
        "aggregates": {
            "avg_accuracy_per_module": {},
            "sessions_completed_count": sum(s["total_sessions"] for s in students),
            "students_at_risk": [],
        },
    }


# ═══════════════════════════════════════════════════════════════
# DATABASE-BACKED QUERIES (fast alternative to JSON scanning)
# ═══════════════════════════════════════════════════════════════

def get_db_sessions(
    player_id: Optional[str] = None,
    module_id: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    """Get sessions from MySQL database (fast).

    Falls back to JSON-based SessionLogger if DB is unavailable.
    """
    if HAS_DB:
        try:
            db = get_db()
            sessions = db.get_sessions(
                player_id=player_id,
                module_id=module_id,
                limit=limit,
            )
            # Add display-friendly module names
            for s in sessions:
                s["module_display"] = get_module_display_name(s.get("module_id", ""))
            return sessions
        except Exception as e:
            print(f"[DataBridge] DB query failed, falling back to JSON: {e}")

    # Fallback: use SessionLogger
    logger = SessionLogger()
    json_sessions = logger.get_sessions(child_id=player_id, module_name=module_id)
    result = []
    for s in json_sessions[:limit]:
        acc = _extract_accuracy(s)
        result.append({
            "session_id": s.get("session_id", ""),
            "module_id": s.get("module_name", ""),
            "module_display": get_module_display_name(s.get("module_name", "")),
            "player_id": s.get("child_id", ""),
            "score": s.get("score", 0),
            "max_streak": 0,
            "accuracy": round(acc, 1),
            "speed": 0,
            "played_at": s.get("date", ""),
            "duration": s.get("duration_seconds", 0),
            "rounds": s.get("rounds_played", 0),
        })
    return result


def get_db_player_stats(player_id: str) -> Dict[str, Any]:
    """Get aggregated player stats from MySQL.

    Returns per-module breakdown with avg_score, avg_accuracy, etc.
    Falls back to empty dict if DB is unavailable.
    """
    if HAS_DB:
        try:
            db = get_db()
            return db.get_player_stats(player_id)
        except Exception as e:
            print(f"[DataBridge] DB stats failed: {e}")

    return {}
