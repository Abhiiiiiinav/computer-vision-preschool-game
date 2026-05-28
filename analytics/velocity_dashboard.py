# analytics/velocity_dashboard.py
"""
Growth Velocity Dashboard
===========================
3-row dashboard showing:
  Top:    5 sparkline charts (score per session per module)
  Middle: Velocity bar chart (positive = improving, negative = declining)
  Bottom: Radar chart of current scores across all modules

Usage:
    python analytics/velocity_dashboard.py
    # or
    from analytics.velocity_dashboard import plot_velocity_dashboard
    plot_velocity_dashboard("child_001", save_path="output.png")
"""

import os
import sys

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

from analytics.velocity_calculator import get_all_velocities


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


MODULE_LABELS = {
    "grab_sort":        "Grab & Sort",
    "memory_game":      "Memory",
    "pose_matching":    "Pose Matching",
    "empathy_training": "Empathy",
    "reading":          "Reading",
}

MODULE_COLORS = {
    "grab_sort":        "#BA7517",
    "memory_game":      "#378ADD",
    "pose_matching":    "#639922",
    "empathy_training": "#D85A30",
    "reading":          "#1D9E75",
}


def plot_velocity_dashboard(child_id, save_path=None, sessions_dir=None):
    """
    Draw the full Growth Velocity Dashboard.
    """
    data    = get_all_velocities(child_id, sessions_dir)
    modules = list(MODULE_LABELS.keys())
    child_name = _get_child_name(child_id)

    fig = plt.figure(figsize=(16, 12))
    fig.suptitle(f"Learning Progress Report — {child_name}",
                 fontsize=18, fontweight="bold", y=0.98)

    gs = gridspec.GridSpec(3, 5, figure=fig,
                           hspace=0.55, wspace=0.4,
                           height_ratios=[2, 1.5, 2])

    # ---- TOP ROW: Score over sessions per module ----
    for col, module in enumerate(modules):
        ax = fig.add_subplot(gs[0, col])
        d  = data[module]
        scores = d["scores"]

        if len(scores) >= 2:
            ax.plot(scores, color=MODULE_COLORS[module], linewidth=2)
            ax.fill_between(range(len(scores)), scores,
                            alpha=0.15, color=MODULE_COLORS[module])

            # Trend line
            x   = np.array(range(len(scores)))
            fit = np.polyfit(x, scores, 1)
            ax.plot(x, np.poly1d(fit)(x),
                    "--", color=MODULE_COLORS[module], alpha=0.5, linewidth=1)
        elif len(scores) == 1:
            ax.bar([0], scores, color=MODULE_COLORS[module], alpha=0.7)
        else:
            ax.text(0.5, 0.5, "No data yet",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=8, color="#AAAAAA")

        ax.set_ylim(0, 105)
        ax.set_title(MODULE_LABELS[module],
                     fontsize=9, color=MODULE_COLORS[module], fontweight="bold")
        ax.set_ylabel("Score %", fontsize=7)
        ax.set_xlabel("Session", fontsize=7)
        ax.tick_params(labelsize=6)
        ax.axhline(80, color="gray", linewidth=0.5, linestyle=":")

        # Velocity label in corner
        v     = d["velocity"]
        arrow = "↑" if v > 0.5 else ("↓" if v < -0.5 else "→")
        color = "green" if v > 0.5 else ("red" if v < -0.5 else "gray")
        ax.text(0.98, 0.95, f"{arrow} {abs(v):.1f}/session",
                ha="right", va="top", transform=ax.transAxes,
                fontsize=7, color=color, fontweight="bold")

    # ---- MIDDLE ROW: Velocity bar chart ----
    ax_vel = fig.add_subplot(gs[1, :])
    velocities = [data[m]["velocity"] for m in modules]
    labels     = [MODULE_LABELS[m] for m in modules]
    colors     = ["#2ecc71" if v >= 0 else "#e74c3c" for v in velocities]

    bars = ax_vel.bar(labels, velocities, color=colors, alpha=0.85, width=0.5)
    ax_vel.axhline(0, color="black", linewidth=0.8)
    ax_vel.set_ylabel("Points per session", fontsize=9)
    ax_vel.set_title("Learning velocity — how fast each skill is improving",
                     fontsize=10, fontweight="bold")

    for bar, v in zip(bars, velocities):
        ax_vel.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + (0.1 if v >= 0 else -0.3),
                    f"{v:+.1f}",
                    ha="center", va="bottom", fontsize=8, fontweight="bold")

    # Projection annotations below each bar
    min_vel = min(velocities) if velocities else 0
    for i, module in enumerate(modules):
        proj = data[module]["projection"]
        ax_vel.text(i, min_vel - 0.4, proj,
                    ha="center", va="top", fontsize=6.5, color="#666666",
                    style="italic")

    # ---- BOTTOM ROW: Radar chart of current scores ----
    ax_radar = fig.add_subplot(gs[2, 1:4], projection="polar")

    N       = len(modules)
    angles  = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]   # close the polygon

    current_scores  = [data[m]["current_score"] for m in modules]
    current_scores += current_scores[:1]

    ax_radar.set_xticks(angles[:-1])
    ax_radar.set_xticklabels(
        [MODULE_LABELS[m] for m in modules],
        fontsize=8
    )
    ax_radar.set_ylim(0, 100)
    ax_radar.set_yticks([20, 40, 60, 80, 100])
    ax_radar.set_yticklabels(["20", "40", "60", "80", "100"], fontsize=6)

    ax_radar.plot(angles, current_scores, "o-",
                  linewidth=2, color="#378ADD")
    ax_radar.fill(angles, current_scores, alpha=0.2, color="#378ADD")

    # Target line at 80%
    target = [80] * (N + 1)
    ax_radar.plot(angles, target, "--", color="gray",
                  linewidth=0.8, alpha=0.5)

    ax_radar.set_title("Current skill profile",
                       fontsize=10, fontweight="bold", pad=20)

    plt.tight_layout(rect=[0, 0, 1, 0.96])

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Dashboard saved to {save_path}")
    else:
        # Save to student-specific folder (folder name = student name)
        child_name_safe = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in child_name)
        child_name_safe = child_name_safe.replace(' ', '_')
        default_path = os.path.join(_PROJECT_ROOT, "data", "reports",
                                     child_name_safe, f"{child_name_safe}_Progress.png")
        os.makedirs(os.path.dirname(default_path), exist_ok=True)
        plt.savefig(default_path, dpi=150, bbox_inches="tight")
        print(f"Dashboard saved to {default_path}")
    plt.close()


if __name__ == "__main__":
    plot_velocity_dashboard("aanya_age6")
