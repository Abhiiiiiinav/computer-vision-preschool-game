"""
Constants — Module Info & Shared Utilities
============================================
Single source of truth for module metadata, display names,
colors, and common helpers used across the dashboard.
"""

from typing import Dict, Any

# ═══════════════════════════════════════════════════════════════
# MODULE DISPLAY INFO
# ═══════════════════════════════════════════════════════════════

MODULE_INFO: Dict[str, Dict[str, str]] = {
    "ball_tracking":    {"name": "Ball Tracking",    "color": "#2196F3", "icon": "[BT]"},
    "grab_sort":        {"name": "Grab & Sort",      "color": "#9C27B0", "icon": "[GS]"},
    "reading":          {"name": "Reading",           "color": "#4CAF50", "icon": "[RD]"},
    "empathy_training": {"name": "Empathy Training",  "color": "#E91E63", "icon": "[EM]"},
    "whos_that":        {"name": "Who's That?",       "color": "#FF9800", "icon": "[WT]"},
    "shape_matching":   {"name": "Shape Matching",    "color": "#00BCD4", "icon": "[SM]"},
    "memory_game":      {"name": "Memory Game",       "color": "#673AB7", "icon": "[MG]"},
}


def get_module_display_name(module_key: str) -> str:
    """Get human-readable module name."""
    return MODULE_INFO.get(module_key, {}).get(
        "name", module_key.replace("_", " ").title()
    )


def get_module_color(module_key: str) -> str:
    """Get module's theme color."""
    return MODULE_INFO.get(module_key, {}).get("color", "#9E9E9E")


# ═══════════════════════════════════════════════════════════════
# PLOTLY RENDER CONFIG
# ═══════════════════════════════════════════════════════════════

PLOTLY_CONFIG = {
    "displayModeBar": False,
    "staticPlot": False,
    "responsive": True,
}


# ═══════════════════════════════════════════════════════════════
# ACCURACY EXTRACTION (shared across data layers)
# ═══════════════════════════════════════════════════════════════

def extract_accuracy(session: Dict[str, Any]) -> float:
    """Extract accuracy from a session, handling all schema variants.

    Returns accuracy as a percentage (0-100).
    Handles:
      - Top-level 'accuracy' field (decimal 0.0-1.0 in new schema)
      - 'metrics.accuracy' (percentage 0-100 in old schema)
      - 'module_extras.accuracy' (percentage 0-100)
    """
    acc = session.get("accuracy", 0)

    if acc and 0 < acc <= 1.0:
        return acc * 100
    if acc and acc > 1.0:
        return min(acc, 100.0)

    metrics = session.get("metrics", {})
    if metrics and "accuracy" in metrics:
        m_acc = metrics["accuracy"]
        if m_acc and m_acc > 0:
            return min(float(m_acc), 100.0)

    extras = session.get("module_extras", {})
    if extras and "accuracy" in extras:
        e_acc = extras["accuracy"]
        if e_acc and e_acc > 0:
            return min(float(e_acc), 100.0)

    return 0.0


# ═══════════════════════════════════════════════════════════════
# FORMATTING HELPERS
# ═══════════════════════════════════════════════════════════════

def format_duration(seconds: float) -> str:
    """Format seconds into human-readable duration."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:.1f} min"
    hours = minutes / 60
    return f"{hours:.1f} hrs"


def risk_badge(level: str) -> str:
    """Return HTML badge for risk level."""
    if level == "low":
        return '<span class="risk-low">LOW RISK</span>'
    elif level == "medium":
        return '<span class="risk-medium">MEDIUM RISK</span>'
    elif level == "high":
        return '<span class="risk-high">HIGH RISK</span>'
    return f'<span style="color: #B4BEE0;">{level.upper()}</span>'


def difficulty_tag(signal: str) -> str:
    """Return HTML tag for difficulty signal."""
    if signal == "upgrade":
        return '<span class="tag-upgrade">Ready to Level Up</span>'
    elif signal == "downgrade":
        return '<span class="tag-downgrade">Needs Support</span>'
    return '<span class="tag-maintain">Good Pace</span>'
