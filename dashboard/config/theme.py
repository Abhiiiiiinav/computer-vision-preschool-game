"""
Theme Configuration — Color System for the Dashboard
======================================================
Centralised theme presets (Plotly colorways + Altair schemes)
and helpers to apply them consistently across all charts.
"""

import plotly.graph_objects as go

_HAS_STREAMLIT = False

# ═══════════════════════════════════════════════════════════════
# THEME PRESETS
# ═══════════════════════════════════════════════════════════════

THEME_PRESETS = {
    "blues": {
        "plotly_colorway": [
            "#64B4FF", "#5AA0E8", "#4F8CD0",
            "#4578B8", "#3A64A0", "#305088", "#253C70",
        ],
        "altair_scheme": "blues",
        "accent": "#64B4FF",
    },
    "viridis": {
        "plotly_colorway": [
            "#440154", "#46327E", "#365C8D", "#277F8E",
            "#1FA187", "#4AC16D", "#9FDA3A", "#FDE725",
        ],
        "altair_scheme": "viridis",
        "accent": "#4AC16D",
    },
    "plasma": {
        "plotly_colorway": [
            "#0D0887", "#5B02A3", "#9A179B",
            "#CB4679", "#EB7852", "#FBB32F", "#F0F921",
        ],
        "altair_scheme": "plasma",
        "accent": "#CB4679",
    },
    "inferno": {
        "plotly_colorway": [
            "#000004", "#420A68", "#932667",
            "#DD513A", "#FCA50A", "#FCFFA4",
        ],
        "altair_scheme": "inferno",
        "accent": "#DD513A",
    },
    "magma": {
        "plotly_colorway": [
            "#000004", "#3B0F70", "#8C2981",
            "#DE4968", "#FE9F6D", "#FCFDBF",
        ],
        "altair_scheme": "magma",
        "accent": "#DE4968",
    },
    "turbo": {
        "plotly_colorway": [
            "#30123B", "#4662D7", "#36AAF9", "#1AE4B6",
            "#72FE5E", "#C8EF34", "#FABA39", "#F66B19", "#CA2A04",
        ],
        "altair_scheme": "turbo",
        "accent": "#36AAF9",
    },
}


# ═══════════════════════════════════════════════════════════════
# THEME HELPERS
# ═══════════════════════════════════════════════════════════════

def get_current_theme() -> dict:
    """Get the current theme config."""
    name = "blues"
    return THEME_PRESETS.get(name, THEME_PRESETS["blues"])


def apply_plotly_theme(fig: go.Figure) -> go.Figure:
    """Apply the current color theme to a Plotly figure."""
    theme = get_current_theme()
    fig.update_layout(colorway=theme["plotly_colorway"])
    return fig


def accent_rgba(theme: dict, alpha: float = 0.15) -> str:
    """Convert theme accent hex to rgba string."""
    h = theme["accent"].lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


def get_plotly_layout_defaults() -> dict:
    """Shared Plotly layout config for dark-theme consistency."""
    return dict(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#B4BEE0"),
    )
