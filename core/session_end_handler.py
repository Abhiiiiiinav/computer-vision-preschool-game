# core/session_end_handler.py
"""
Session End Handler
====================
Call on_session_end() at the end of EVERY module session.
It runs the milestone checker, updates the difficulty state,
and generates updated report images automatically.

Usage:
    from core.session_end_handler import on_session_end
    new_badges = on_session_end(child_id, "grab_sort", metrics, difficulty_engine)
"""

import os
import sys

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from core.milestone_checker import MilestoneChecker


def on_session_end(child_id, module_name, metrics, difficulty_engine=None):
    """
    Call this at the end of every module session.
    Handles milestone checking and report generation automatically.

    Args:
        child_id:          The child's unique ID
        module_name:       Which module was played
        metrics:           Dict of session metrics
        difficulty_engine: Optional DifficultyEngine instance

    Returns:
        List of newly earned milestone IDs
    """
    reports_dir = os.path.join(_PROJECT_ROOT, "data", "reports")
    os.makedirs(reports_dir, exist_ok=True)

    # 1. Check milestones
    checker    = MilestoneChecker()
    new_badges = checker.check_all(child_id)

    # 2. Try to regenerate dashboard images (non-critical — don't crash if matplotlib unavailable)
    try:
        from analytics.velocity_dashboard import plot_velocity_dashboard
        from analytics.milestone_map import plot_milestone_map

        plot_velocity_dashboard(
            child_id,
            save_path=os.path.join(reports_dir, f"{child_id}_velocity.png")
        )
        plot_milestone_map(
            child_id,
            save_path=os.path.join(reports_dir, f"{child_id}_milestones.png")
        )
    except Exception as e:
        print(f"[SessionEnd] Report generation skipped: {e}")

    # 3. Print session summary
    print(f"\n{'='*50}")
    print(f"Session complete — {child_id} / {module_name}")
    print(f"  Accuracy:       {metrics.get('accuracy', 'N/A')}%")
    print(f"  New milestones: {new_badges if new_badges else 'none'}")
    if difficulty_engine:
        level = difficulty_engine.get_level(child_id, module_name)
        print(f"  Difficulty now: {level}/10")
    print(f"{'='*50}\n")

    return new_badges
