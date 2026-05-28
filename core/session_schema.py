"""
Session Schema and Module Extras Definitions
=============================================
Defines the standardized schema for module_extras field in session logs.
Each module captures different metrics - this file documents the expected structure.

Based on research-backed metrics for early childhood education (ages 4-7).
"""

from typing import Dict, List, Any, TypedDict, Optional


# ═══════════════════════════════════════════════════════════════
# MODULE EXTRAS SCHEMAS
# ═══════════════════════════════════════════════════════════════

class BallTrackingExtras(TypedDict, total=False):
    """Ball Tracking module-specific metrics."""
    targets_hit: int
    targets_missed: int
    avg_reaction_ms: float
    categories_covered: List[str]
    streak_max: int
    difficulty_level: str  # "EASY", "MEDIUM", "HARD"


class ShapeMatchExtras(TypedDict, total=False):
    """Shape Match module-specific metrics."""
    shapes_identified: int
    wrong_shapes: Dict[str, int]  # {"triangle": 2, "pentagon": 1}
    rotation_errors: int  # identified wrong due to rotation
    shapes_seen: List[str]


class EmpathyTrainingExtras(TypedDict, total=False):
    """Empathy Training module-specific metrics.
    
    UNIQUE METRIC: emotion_attempts tracks confusion patterns
    (e.g., "Worried vs Scared" confusion for clinical insights)
    """
    emotion_attempts: List[Dict[str, str]]  # [{"shown": "happy", "chosen": "worried"}]
    scenario_ids_seen: List[str]
    correct_emotions: int
    incorrect_emotions: int
    emotion_confusion_matrix: Optional[Dict[str, Dict[str, int]]]  # {"happy": {"sad": 2}}


class MemoryGameExtras(TypedDict, total=False):
    """Memory Game module-specific metrics."""
    pairs_found: int
    total_flips: int
    levels_completed: int
    avg_reveal_to_match_ms: float
    grid_size: str  # "2x2", "3x2", "4x3"
    thematic_set: Optional[str]  # "animals", "foods", "mixed"


class ReadingExtras(TypedDict, total=False):
    """Reading module-specific metrics."""
    words_completed: int
    avg_attempts_per_word: float
    letters_misplaced: Dict[str, int]  # {"a": 3, "t": 1}
    phonics_level: str  # "CVC", "CCVC", "digraphs"
    words_seen: List[str]


class GrabSortExtras(TypedDict, total=False):
    """Grab & Sort module-specific metrics."""
    objects_sorted: int
    wrong_bins: int
    wrong_bin_detail: Dict[str, int]  # {"apple→vehicles": 1}
    categories_seen: List[str]
    streak_max: int
    difficulty_level: str


class WhosThatExtras(TypedDict, total=False):
    """Who's That? module-specific metrics.
    
    UNIQUE METRIC: clue_strategy tracks scaffolding needs
    (high clues + low accuracy = struggling despite support)
    """
    riddles_solved: int
    avg_clues_used: float
    clue_strategy: List[Dict[str, Any]]  # [{"riddle_id": "x", "clues": ["habitat"]}]
    total_stars: int
    clue_dependency_score: float  # 0-1, higher = more clues needed


# ═══════════════════════════════════════════════════════════════
# COMPLETE SESSION SCHEMA
# ═══════════════════════════════════════════════════════════════

class EnhancedSessionData(TypedDict):
    """Complete session data structure with module_extras."""
    session_id: str
    child_id: str
    module_name: str
    date: str  # ISO format
    duration_seconds: float
    
    # Core metrics (all modules)
    score: int
    accuracy: float  # 0.0 to 1.0
    rounds_played: int
    
    # Module-specific data (flexible JSON field)
    module_extras: Dict[str, Any]
    
    # Question-level data (optional, for detailed analysis)
    question_attempts: Optional[List[Dict[str, Any]]]


# ═══════════════════════════════════════════════════════════════
# MODULE EXTRAS MAPPING
# ═══════════════════════════════════════════════════════════════

MODULE_EXTRAS_SCHEMA = {
    "ball_tracking": {
        "targets_hit": int,
        "targets_missed": int,
        "avg_reaction_ms": float,
        "categories_covered": list,
        "streak_max": int,
        "difficulty_level": str,
    },
    "shape_match": {
        "shapes_identified": int,
        "wrong_shapes": dict,
        "rotation_errors": int,
        "shapes_seen": list,
    },
    "empathy_training": {
        "emotion_attempts": list,
        "scenario_ids_seen": list,
        "correct_emotions": int,
        "incorrect_emotions": int,
        "emotion_confusion_matrix": dict,
    },
    "memory_game": {
        "pairs_found": int,
        "total_flips": int,
        "levels_completed": int,
        "avg_reveal_to_match_ms": float,
        "grid_size": str,
        "thematic_set": str,
    },
    "reading": {
        "words_completed": int,
        "avg_attempts_per_word": float,
        "letters_misplaced": dict,
        "phonics_level": str,
        "words_seen": list,
    },
    "grab_sort": {
        "objects_sorted": int,
        "wrong_bins": int,
        "wrong_bin_detail": dict,
        "categories_seen": list,
        "streak_max": int,
        "difficulty_level": str,
    },
    "whos_that": {
        "riddles_solved": int,
        "avg_clues_used": float,
        "clue_strategy": list,
        "total_stars": int,
        "clue_dependency_score": float,
    },
}


# ═══════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

def validate_module_extras(module_name: str, extras: Dict[str, Any]) -> bool:
    """Validate that module_extras contains expected fields for the module.
    
    Args:
        module_name: Name of the module
        extras: The module_extras dictionary to validate
        
    Returns:
        True if valid, False otherwise
    """
    if module_name not in MODULE_EXTRAS_SCHEMA:
        return False
    
    expected_schema = MODULE_EXTRAS_SCHEMA[module_name]
    
    # Check that all provided keys are expected
    for key in extras.keys():
        if key not in expected_schema:
            print(f"[SessionSchema] Warning: Unexpected key '{key}' in {module_name} extras")
            return False
    
    # Type checking (basic)
    for key, expected_type in expected_schema.items():
        if key in extras:
            if not isinstance(extras[key], expected_type):
                print(f"[SessionSchema] Warning: '{key}' should be {expected_type}, got {type(extras[key])}")
                return False
    
    return True


def get_module_extras_template(module_name: str) -> Dict[str, Any]:
    """Get an empty template for module_extras for a given module.
    
    Args:
        module_name: Name of the module
        
    Returns:
        Dictionary with all expected keys initialized to default values
    """
    if module_name not in MODULE_EXTRAS_SCHEMA:
        return {}
    
    schema = MODULE_EXTRAS_SCHEMA[module_name]
    template = {}
    
    for key, expected_type in schema.items():
        if expected_type == int:
            template[key] = 0
        elif expected_type == float:
            template[key] = 0.0
        elif expected_type == str:
            template[key] = ""
        elif expected_type == list:
            template[key] = []
        elif expected_type == dict:
            template[key] = {}
        else:
            template[key] = None
    
    return template


# ═══════════════════════════════════════════════════════════════
# TIER-BASED METRICS (for dashboard aggregation)
# ═══════════════════════════════════════════════════════════════

METRIC_TIERS = {
    "engagement": [
        "total_sessions",
        "avg_session_duration_minutes",
        "sessions_this_week",
        "module_selection_frequency",
        "xp_earned_trend",
    ],
    "accuracy": [
        "overall_accuracy_pct",
        "per_module_accuracy",
        "streak_max",
        "streak_current",
        "difficulty_level_distribution",
    ],
    "speed": [
        "avg_time_per_question_seconds",
        "fast_wrong_rate",  # answered in <2s AND wrong
        "slow_correct_rate",  # took long but correct
    ],
    "pattern": [
        "weakest_module",
        "emotion_confusion_matrix",  # UNIQUE to Empathy Training
        "clue_dependency_score",  # UNIQUE to Who's That
        "wrong_category_pattern",
        "improvement_velocity",
    ],
}


def get_metrics_by_tier(tier: str) -> List[str]:
    """Get list of metrics for a specific tier.
    
    Args:
        tier: One of "engagement", "accuracy", "speed", "pattern"
        
    Returns:
        List of metric names in that tier
    """
    return METRIC_TIERS.get(tier, [])
