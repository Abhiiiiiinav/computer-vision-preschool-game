# analytics/difficulty_chart.py
"""
Difficulty History Chart
=========================
Draws a line chart showing how difficulty level changed
over time for one child in one module.
Green dots = level went up. Red dots = level went down.

Usage:
    python analytics/difficulty_chart.py
    # or
    from analytics.difficulty_chart import plot_difficulty_history
    plot_difficulty_history("child_001", "grab_sort")
"""

import json
import os
import sys

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend (safe for headless)
import matplotlib.pyplot as plt

_DEFAULT_STORAGE = os.path.join(_PROJECT_ROOT, "data", "difficulty_state.json")


def _get_child_name(child_id):
    """Get child name from ID, fallback to ID if not found."""
    try:
        from core.child_profile import ChildProfileManager
        manager = ChildProfileManager()
        profile = manager.get_child(child_id)
        if profile:
            return profile.name
    except Exception:
        pass
    return child_id


def plot_difficulty_history(child_id, module_name,
                            storage_path=None,
                            save_path=None):
    """
    Draws a line chart showing how difficulty level changed
    over time for one child in one module.
    """
    storage_path = storage_path or _DEFAULT_STORAGE
    child_name = _get_child_name(child_id)

    if not os.path.exists(storage_path):
        print("No difficulty data found yet.")
        return

    with open(storage_path, encoding="utf-8") as f:
        state = json.load(f)

    key = f"{child_id}__{module_name}"
    if key not in state:
        print(f"No data for {child_id} / {module_name}")
        return

    history = state[key]["history"]
    if not history:
        print("No level changes recorded yet — play more sessions first.")
        return

    # Build a line: starts at STARTING_LEVEL = 3.0, then each change
    levels = [3.0]
    colors = []
    for event in history:
        levels.append(event["to"])
        colors.append("green" if event["change"] == "up" else "red")

    x = list(range(len(levels)))

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(x, levels, color="steelblue", linewidth=2, zorder=1)

    # Dots for each change event
    for xi, yi, col in zip(x[1:], levels[1:], colors):
        ax.scatter(xi, yi, color=col, s=80, zorder=2)

    # Shade zones
    ax.axhspan(1,  4,  alpha=0.08, color="green",  label="Easy zone")
    ax.axhspan(4,  7,  alpha=0.08, color="orange", label="Medium zone")
    ax.axhspan(7,  10, alpha=0.08, color="red",    label="Hard zone")

    ax.set_ylim(0.5, 10.5)
    ax.set_xlabel("Adjustment event number")
    ax.set_ylabel("Difficulty level")
    ax.set_title(f"Challenge Level History — {child_name}", fontsize=14, fontweight="bold")
    ax.legend(loc="upper left")
    plt.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150)
        print(f"Chart saved to {save_path}")
    else:
        # Save to student-specific folder (folder name = student name)
        child_name_safe = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in child_name)
        child_name_safe = child_name_safe.replace(' ', '_')
        default_path = os.path.join(_PROJECT_ROOT, "data", "reports",
                                     child_name_safe, f"{child_name_safe}_Challenge_Levels.png")
        os.makedirs(os.path.dirname(default_path), exist_ok=True)
        plt.savefig(default_path, dpi=150)
        print(f"Chart saved to {default_path}")
    plt.close()


if __name__ == "__main__":
    # Try with demo child or first available child
    plot_difficulty_history("aanya_age6", "grab_sort")
