"""
Kid UI Components — Reusable building blocks for the kindergarten dashboard.
"""

from dash import html, dcc
import dash_bootstrap_components as dbc

from dashboard.config.kid_theme import (
    COLORS, MODULE_COLORS, ACTIVITY_CATEGORIES,
    get_level, get_next_level,
)
from dashboard.config.constants import get_module_display_name, format_duration


# ═══════════════════════════════════════════════════════════════
# HEADER — Title + Mascot
# ═══════════════════════════════════════════════════════════════

def make_header(child_name="Learner"):
    return html.Div([
        html.Div([
            html.H1(f"🌈 {child_name}'s Learning World"),
            html.P("Let's learn and have fun! ✨",
                   style={"color": "#7A6B8E", "fontSize": "1rem",
                          "fontWeight": "600", "margin": "4px 0 0 0"}),
        ]),
        html.Div([
            html.Span("🐻", className="mascot-emoji", id="mascot",
                       title="Hi there! Click me!"),
        ]),
    ], className="kid-header")


# ═══════════════════════════════════════════════════════════════
# PROGRESS DASHBOARD — Bar + Stars + Level
# ═══════════════════════════════════════════════════════════════

def make_progress_dashboard(total_sessions=0, accuracy=0, streak=0):
    stars = int(total_sessions * (accuracy / 100)) if accuracy else 0
    level = get_level(stars)
    next_lvl = get_next_level(stars)
    progress_pct = min(100, (stars / max(next_lvl["min_stars"], 1)) * 100)

    return html.Div([
        html.Div([
            # Left: Level + Stars
            html.Div([
                html.Span(level["name"],
                          className="level-badge",
                          style={"background": level["color"]}),
                html.Span(f"  ⭐ {stars} stars", className="star-display",
                          style={"marginLeft": "12px", "color": "#4A3B5C",
                                 "fontWeight": "700"}),
            ], style={"marginBottom": "12px"}),

            # Progress bar
            html.Div([
                html.Div(
                    f"{progress_pct:.0f}%",
                    className="progress-bar-inner",
                    style={"width": f"{max(progress_pct, 8)}%"},
                ),
            ], className="progress-bar-outer"),

            # Bottom stats
            html.Div([
                html.Span(f"🎮 {total_sessions} games played",
                          style={"marginRight": "24px", "color": "#7A6B8E",
                                 "fontWeight": "600", "fontSize": "0.9rem"}),
                html.Span(f"🎯 {accuracy:.0f}% accuracy",
                          style={"marginRight": "24px", "color": "#7A6B8E",
                                 "fontWeight": "600", "fontSize": "0.9rem"}),
                html.Span(f"🔥 {streak} day streak",
                          style={"color": "#7A6B8E",
                                 "fontWeight": "600", "fontSize": "0.9rem"}),
            ], style={"marginTop": "10px"}),
        ]),
    ], className="progress-section")


# ═══════════════════════════════════════════════════════════════
# ACTIVITY CARDS — Colors, Animals, Fruits, Shapes
# ═══════════════════════════════════════════════════════════════

def make_activity_card(category_key, delay_idx=0):
    cat = ACTIVITY_CATEGORIES[category_key]
    return html.Div([
        html.Span(cat["emoji"], className="card-emoji"),
        html.Div(cat["title"], className="card-title"),
        html.Div(
            " · ".join(cat["items"][:3]),
            style={"color": "rgba(255,255,255,0.85)", "fontSize": "0.85rem",
                   "marginBottom": "12px", "fontWeight": "600"},
        ),
        html.Button("Let's Play! 🎮", className="card-btn",
                     id=f"card-btn-{category_key}"),
    ], className="activity-card",
       style={"background": cat["gradient"],
              "animationDelay": f"{delay_idx * 0.1}s"},
       id=f"card-{category_key}")


def make_activity_grid():
    cards = []
    for i, key in enumerate(ACTIVITY_CATEGORIES):
        cards.append(dbc.Col(make_activity_card(key, i), width=6, lg=3,
                             className="mb-3"))
    return dbc.Row(cards, className="g-3")


# ═══════════════════════════════════════════════════════════════
# METRIC CARD — Kid style
# ═══════════════════════════════════════════════════════════════

def make_kid_metric(emoji, value, label, border_color="#C4A8FF", delay=0):
    return html.Div([
        html.Div(emoji, className="metric-emoji"),
        html.Div(str(value), className="metric-value"),
        html.Div(label, className="metric-label"),
    ], className="kid-metric",
       style={"borderColor": border_color,
              "animationDelay": f"{delay * 0.1}s"})


# ═══════════════════════════════════════════════════════════════
# FEEDBACK AREA
# ═══════════════════════════════════════════════════════════════

def make_feedback_area():
    return html.Div([
        html.H3("🌟 Feedback Zone", style={"color": "#4A3B5C",
                 "fontWeight": "800", "marginBottom": "8px"}),
        html.Div(id="feedback-content", children=[
            html.P("Complete an activity to see your results! 🎯",
                   style={"color": "#A898BC", "fontSize": "1.1rem",
                          "fontWeight": "600"}),
        ]),
    ], className="feedback-area", id="feedback-area")


def make_live_panel():
    """Live panel - Camera check removed."""
    return html.Div([
        html.H3("🎮 Game Tips",
                 style={"color": "#4A3B5C", "fontWeight": "800",
                        "marginBottom": "12px"}),
        html.Div([
            html.P("💡 Play regularly to build your streak!", 
                   style={"color": "#7A6B8E", "marginBottom": "8px"}),
            html.P("🎯 Try different games to learn more!", 
                   style={"color": "#7A6B8E", "marginBottom": "8px"}),
            html.P("⭐ Keep practicing to improve your scores!", 
                   style={"color": "#7A6B8E"}),
        ], style={"padding": "12px"}),
    ], className="live-panel")


# ═══════════════════════════════════════════════════════════════
# SESSION LOG CARD — Kid version
# ═══════════════════════════════════════════════════════════════

def make_session_entry(module_key, accuracy, date_str, duration_seconds):
    info = MODULE_COLORS.get(module_key, {"color": "#C4A8FF", "emoji": "📚"})
    acc_color = "#4CD97B" if accuracy >= 80 else (
        "#FFD966" if accuracy >= 50 else "#FF8A8A")
    acc_emoji = "⭐" if accuracy >= 80 else ("👍" if accuracy >= 50 else "💪")

    return html.Div([
        html.Div([
            html.Span(f"{info['emoji']} {get_module_display_name(module_key)}",
                      style={"color": "#4A3B5C", "fontWeight": "700",
                             "fontSize": "0.9rem"}),
            html.Span(f"{acc_emoji} {accuracy:.0f}%",
                      style={"color": acc_color, "fontWeight": "800",
                             "float": "right", "fontSize": "0.95rem"}),
        ]),
        html.Div(f"{date_str} · {format_duration(duration_seconds)}",
                 style={"color": "#A898BC", "fontSize": "0.78rem",
                        "fontWeight": "600", "marginTop": "2px"}),
    ], className="session-card",
       style={"borderLeftColor": info["color"]})


# ═══════════════════════════════════════════════════════════════
# CHART WRAPPER
# ═══════════════════════════════════════════════════════════════

def chart_card(title, emoji, graph_id, figure, height=None, delay=0):
    style = {}
    if delay:
        style["animationDelay"] = f"{delay * 0.15}s"

    graph_style = {"height": f"{height}px"} if height else {}

    return html.Div([
        html.H3(f"{emoji} {title}"),
        dcc.Graph(figure=figure,
                  id=graph_id,
                  config={"displayModeBar": False, "responsive": True},
                  style=graph_style),
    ], className="chart-card", style=style)
