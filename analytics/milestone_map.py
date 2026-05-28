# analytics/milestone_map.py
"""
Milestone Map Visualisation
==============================
Draws a visual trophy cabinet showing earned vs unearned milestones.
Earned = coloured circle with tick and date.
Unearned = grey empty circle.

Usage:
    python analytics/milestone_map.py
    # or
    from analytics.milestone_map import plot_milestone_map
    plot_milestone_map("child_001", save_path="output.png")
"""

import json
import os
import sys

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from core.milestone_registry import MILESTONES

_DEFAULT_PROFILES = os.path.join(_PROJECT_ROOT, "data", "milestone_profiles.json")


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


DOMAIN_COLORS = {
    "gross_motor":      "#639922",
    "cognitive":        "#BA7517",
    "language":         "#1D9E75",
    "fine_motor":       "#7F77DD",
    "social_emotional": "#D85A30",
}

DOMAIN_LABELS = {
    "gross_motor":      "Gross Motor",
    "cognitive":        "Cognitive",
    "language":         "Language",
    "fine_motor":       "Fine Motor",
    "social_emotional": "Social-Emotional",
}


def plot_milestone_map(child_id,
                       profiles_path=None,
                       save_path=None):
    """
    Draw a visual trophy cabinet showing earned vs unearned milestones.
    """
    profiles_path = profiles_path or _DEFAULT_PROFILES
    child_name = _get_child_name(child_id)

    if not os.path.exists(profiles_path):
        print("No milestone profiles file found — run a session first.")
        return

    with open(profiles_path, encoding="utf-8") as f:
        profiles = json.load(f)

    profile = profiles.get(child_id, {})
    earned  = profile.get("milestones_earned", {})

    # Group milestones by domain
    by_domain = {}
    for m in MILESTONES:
        by_domain.setdefault(m["domain"], []).append(m)

    domains = list(DOMAIN_LABELS.keys())
    n_cols  = max(len(by_domain.get(d, [])) for d in domains)
    n_rows  = len(domains)

    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(-0.5, n_cols + 0.5)
    ax.set_ylim(-0.5, n_rows)
    ax.axis("off")
    ax.set_title(f"Achievement Badges — {child_name}", fontsize=18, fontweight="bold", pad=20)

    for row, domain in enumerate(reversed(domains)):
        milestones = by_domain.get(domain, [])
        color      = DOMAIN_COLORS[domain]
        label      = DOMAIN_LABELS[domain]

        # Domain label on the left
        ax.text(-0.3, row, label, fontsize=10, fontweight="bold",
                color=color, va="center", ha="right")

        for col, m in enumerate(milestones):
            is_earned  = m["id"] in earned
            face_color = color if is_earned else "#E8E8E8"
            edge_color = color if is_earned else "#BBBBBB"

            circle = plt.Circle((col, row), 0.35,
                                color=face_color,
                                ec=edge_color, lw=1.5, zorder=2)
            ax.add_patch(circle)

            if is_earned:
                # Tick mark
                ax.text(col, row + 0.05, "✓",
                        fontsize=14, color="white",
                        ha="center", va="center", fontweight="bold", zorder=3)
                # Date below
                date = earned[m["id"]].get("earned_date", "")
                ax.text(col, row - 0.42, date,
                        fontsize=6, color=color, ha="center", va="top")
            else:
                ax.text(col, row, "?",
                        fontsize=12, color="#AAAAAA",
                        ha="center", va="center", zorder=3)

            # Milestone name below the circle
            ax.text(col, row - 0.55, m["name"],
                    fontsize=7, ha="center", va="top",
                    color="#444444", wrap=True)

    plt.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Milestone map saved to {save_path}")
    else:
        # Save to student-specific folder (folder name = student name)
        child_name_safe = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in child_name)
        child_name_safe = child_name_safe.replace(' ', '_')
        default_path = os.path.join(_PROJECT_ROOT, "data", "reports",
                                     child_name_safe, f"{child_name_safe}_Achievements.png")
        os.makedirs(os.path.dirname(default_path), exist_ok=True)
        plt.savefig(default_path, dpi=150, bbox_inches="tight")
        print(f"Milestone map saved to {default_path}")
    plt.close()


if __name__ == "__main__":
    plot_milestone_map("aanya_age6")
