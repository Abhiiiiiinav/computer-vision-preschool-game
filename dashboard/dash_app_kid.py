"""
Smart Learning Dashboard — Kid-Friendly Plotly Dash Version
=============================================================
Run:  python dashboard/dash_app_kid.py
      (opens at http://localhost:8050)

Features:
  - Pastel colors, rounded cards, big buttons
  - Bounce/wiggle/sparkle animations
  - Progress dashboard with stars & levels
  - Activity cards (colors, animals, fruits, shapes)
  - 5 kid-friendly Plotly graphs
  - Interactive feedback zone
  - Live detection panel
"""

import os, sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import dash
from dash import html, dcc, Input, Output, State, callback, no_update, ctx
import dash_bootstrap_components as dbc
import pandas as pd

from dashboard.dash_data import load_students, load_data, verify_pin, clear_cache
from dashboard.kid_css import KID_CSS
from dashboard.kid_components import (
    make_header, make_progress_dashboard, make_activity_grid,
    make_kid_metric, make_feedback_area, make_live_panel,
    make_session_entry, chart_card,
)
from dashboard.dash_charts_kid import (
    make_progress_bars, make_learning_growth, make_mastery_donut,
    make_star_rewards, make_activity_heatmap, make_engagement_donut,
    make_accuracy_timeline_kid, empty_kid,
)
from dashboard.config.kid_theme import COLORS, MODULE_COLORS, ACTIVITY_CATEGORIES
from dashboard.config.constants import (
    get_module_display_name, get_module_color, format_duration,
)

# ═══════════════════════════════════════════════════════════════
# APP INIT
# ═══════════════════════════════════════════════════════════════

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.FLATLY,
        "https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap",
    ],
    suppress_callback_exceptions=True,
    title="🌈 Smart Learning Dashboard",
)
server = app.server

app.index_string = f'''
<!DOCTYPE html>
<html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <style>
        {KID_CSS}
        </style>
    </head>
    <body>
        {{%app_entry%}}
        <footer>
            {{%config%}}
            {{%scripts%}}
            {{%renderer%}}
        </footer>
    </body>
</html>
'''

# ═══════════════════════════════════════════════════════════════
# LAYOUT WRAPPER
# ═══════════════════════════════════════════════════════════════

app.layout = html.Div([
    # Stores
    dcc.Store(id="auth-store", storage_type="session", data={"ok": False}),
    dcc.Store(id="selected-card", data=None),
    dcc.Interval(id="live-interval", interval=3000, n_intervals=0, disabled=True),
    # Page content
    html.Div(id="page-content"),
], style={
    "minHeight": "100vh",
    "padding": "20px 24px",
    "fontFamily": "'Nunito', sans-serif",
})


# ═══════════════════════════════════════════════════════════════
# LOGIN LAYOUT
# ═══════════════════════════════════════════════════════════════

def login_layout(error=False):
    return dbc.Container([
        dbc.Row(dbc.Col([
            html.Div([
                html.Div("🐻", style={"fontSize": "4rem", "textAlign": "center",
                                        "animation": "bounce 2s ease-in-out infinite"}),
                html.H2("🌈 Smart Learning", className="text-center",
                         style={"fontWeight": "900", "color": "#4A3B5C",
                                "margin": "8px 0"}),
                html.P("Welcome back, Teacher! 👋",
                       className="text-center",
                       style={"color": "#7A6B8E", "fontWeight": "600",
                              "marginBottom": "24px"}),
                dbc.Input(id="pin-input", type="password",
                          placeholder="Enter PIN 🔑",
                          className="mb-3",
                          maxLength=6,
                          style={"borderRadius": "16px", "padding": "12px 16px",
                                 "fontSize": "1.1rem", "border": "2px solid #C4A8FF",
                                 "textAlign": "center"}),
                dbc.Button("Let's Go! 🚀", id="login-btn",
                           className="w-100 mb-3",
                           style={"borderRadius": "16px", "padding": "12px",
                                  "fontSize": "1.1rem", "fontWeight": "700",
                                  "background": "linear-gradient(135deg, #FF9BB3, #C4A8FF)",
                                  "border": "none",
                                  "boxShadow": "0 4px 16px rgba(196,168,255,0.3)"}),
                html.Div("Oops! Wrong PIN. Try 1234 🔑",
                         style={"color": "#FF8A8A", "textAlign": "center",
                                "fontWeight": "600",
                                "display": "block" if error else "none"}),
                html.P("Smart Learning System for Early Education 🎓",
                       className="text-center mt-3",
                       style={"fontSize": "0.8rem", "color": "#A898BC"}),
            ], style={
                "background": "white",
                "borderRadius": "28px",
                "padding": "40px 36px",
                "boxShadow": "0 8px 40px rgba(180,140,200,0.2)",
                "border": "2px solid rgba(196,168,255,0.2)",
            }),
        ], width={"size": 4, "offset": 4}), className="mt-5 pt-5"),
    ], fluid=True)


# ═══════════════════════════════════════════════════════════════
# DASHBOARD LAYOUT
# ═══════════════════════════════════════════════════════════════

def dashboard_layout():
    students = load_students()
    if not students:
        return html.Div([
            html.Div("🎈", style={"fontSize": "4rem", "textAlign": "center"}),
            html.H3("No students found yet!",
                     style={"textAlign": "center", "color": "#7A6B8E"}),
        ], style={"marginTop": "100px"})

    opts = [{"label": f"👦 {s['name']}", "value": s["child_id"]} for s in students]

    return html.Div([
        # ── Top Bar: Student picker + controls ──
        dbc.Row([
            dbc.Col([
                html.Label("👦 Choose Student:",
                           style={"fontWeight": "700", "color": "#4A3B5C",
                                  "fontSize": "0.95rem", "marginBottom": "4px"}),
                dcc.Dropdown(id="student-dd", options=opts,
                             value=opts[0]["value"], clearable=False,
                             style={"borderRadius": "16px"}),
            ], width=4),
            dbc.Col([
                html.Div([
                    dbc.Button("🔄 Refresh", id="refresh-btn", size="sm",
                               className="me-2",
                               style={"borderRadius": "14px", "fontWeight": "700",
                                      "background": "#7EC8E3", "border": "none",
                                      "padding": "8px 20px"}),
                    dbc.Button("🚪 Logout", id="logout-btn", size="sm",
                               style={"borderRadius": "14px", "fontWeight": "700",
                                      "background": "#FF9BB3", "border": "none",
                                      "padding": "8px 20px"}),
                ], style={"textAlign": "right", "marginTop": "24px"}),
            ], width={"size": 4, "offset": 4}),
        ], className="mb-3"),

        # ── Main content (filled by callback) ──
        html.Div(id="kid-header-area"),
        html.Div(id="progress-area"),
        html.Div(id="metrics-area"),
        html.Div(id="activity-area"),
        html.Div(id="charts-area"),
        html.Div(id="bottom-area"),
    ])


# ═══════════════════════════════════════════════════════════════
# CALLBACKS
# ═══════════════════════════════════════════════════════════════

# ── Page routing ──
@callback(Output("page-content", "children"), Input("auth-store", "data"))
def route(auth):
    if auth and auth.get("ok"):
        return dashboard_layout()
    return login_layout()

# ── Login ──
@callback(Output("auth-store", "data", allow_duplicate=True),
          Input("login-btn", "n_clicks"),
          State("pin-input", "value"),
          prevent_initial_call=True)
def do_login(n, pin):
    if n and verify_pin(pin or ""):
        return {"ok": True}
    return no_update

# ── Logout ──
@callback(Output("auth-store", "data", allow_duplicate=True),
          Input("logout-btn", "n_clicks"),
          prevent_initial_call=True)
def do_logout(n):
    return {"ok": False} if n else no_update

# ── Refresh ──
@callback(Output("refresh-btn", "children"),
          Input("refresh-btn", "n_clicks"),
          prevent_initial_call=True)
def do_refresh(n):
    clear_cache()
    return "✅ Done!"


# ── MAIN DASHBOARD UPDATE ──
@callback(
    Output("kid-header-area", "children"),
    Output("progress-area", "children"),
    Output("metrics-area", "children"),
    Output("activity-area", "children"),
    Output("charts-area", "children"),
    Output("bottom-area", "children"),
    Input("student-dd", "value"),
    Input("refresh-btn", "n_clicks"),
)
def update_dashboard(child_id, _refresh):
    if not child_id:
        return (no_update,) * 6

    data = load_data(child_id)
    if not data or "error" in data:
        err_msg = data.get("error", "Load failed") if data else "Load failed"
        err = html.Div([
            html.Div("😿", style={"fontSize": "3rem", "textAlign": "center"}),
            html.P(err_msg, style={"color": "#FF8A8A", "textAlign": "center"}),
        ])
        return err, "", "", "", "", ""

    profile = data.get("profile", {})
    eng = data.get("engagement", {})
    acc = data.get("accuracy", {})
    spd = data.get("speed", {})
    vel = data.get("velocity", {})
    pred = data.get("predictive", {})
    streak = data.get("streak", 0)
    m_counts = data.get("module_session_counts", {})
    df = data.get("_sessions_df", pd.DataFrame())
    if not isinstance(df, pd.DataFrame):
        df = pd.DataFrame()
    per_mod = acc.get("per_module_accuracy", {})

    # ── 1. HEADER ──
    header = make_header(profile.get("name", "Learner"))

    # ── 2. PROGRESS DASHBOARD ──
    progress = make_progress_dashboard(
        total_sessions=eng.get("total_sessions", 0),
        accuracy=acc.get("overall_accuracy_pct", 0),
        streak=streak,
    )

    # ── 3. METRICS ROW ──
    risk = pred.get("predicted_accuracy", {}).get("risk_level", "unknown")
    risk_emoji = {"low": "✅", "medium": "⚡", "high": "🆘"}.get(risk, "❓")
    avg_t = spd.get("avg_time_per_question_seconds", 0)

    metrics = dbc.Row([
        dbc.Col(make_kid_metric("🎮", eng.get("total_sessions", 0),
                                "Games Played", "#7EC8E3", 0), width=6, lg=2),
        dbc.Col(make_kid_metric("🎯", f"{acc.get('overall_accuracy_pct', 0):.0f}%",
                                "Accuracy", "#7ED8A6", 1), width=6, lg=2),
        dbc.Col(make_kid_metric("⏱️", f"{eng.get('avg_session_duration_minutes', 0):.0f}m",
                                "Avg Time", "#FFD966", 2), width=6, lg=2),
        dbc.Col(make_kid_metric("📅", eng.get("sessions_this_week", 0),
                                "This Week", "#C4A8FF", 3), width=6, lg=2),
        dbc.Col(make_kid_metric("🔥", f"{streak}d",
                                "Streak", "#FFB87A", 4), width=6, lg=2),
        dbc.Col(make_kid_metric(risk_emoji, risk.upper() if risk != "unknown" else "—",
                                "Status", "#FF9BB3", 5), width=6, lg=2),
    ], className="g-3 mb-3")

    # ── 4. ACTIVITY CARDS ──
    activity = html.Div(style={"display": "none"})

    # ── 5. CHARTS (2-column layout) ──
    charts = html.Div([
        html.H3("📊 Your Progress",
                 style={"color": "#4A3B5C", "fontWeight": "800",
                        "marginBottom": "16px"}),
        dbc.Row([
            # Left column
            dbc.Col([
                chart_card("Topic Scores", "📊", "chart-progress",
                           make_progress_bars(per_mod), delay=0),
                chart_card("Learning Growth", "📈", "chart-growth",
                           make_learning_growth(df), delay=2),
                chart_card("Activity Map", "🗓️", "chart-heatmap",
                           make_activity_heatmap(df), delay=4),
            ], width=12, lg=7),
            # Right column
            dbc.Col([
                chart_card("Category Mastery", "🏆", "chart-mastery",
                           make_mastery_donut(per_mod), delay=1),
                chart_card("Star Rewards", "⭐", "chart-stars",
                           make_star_rewards(df), delay=3),
                chart_card("Session Mix", "🎯", "chart-engagement",
                           make_engagement_donut(m_counts), height=260, delay=5),
            ], width=12, lg=5),
        ], className="g-3"),
    ])

    # ── 6. BOTTOM: Feedback + Live Panel + Session Log ──
    # Session log entries
    log_entries = []
    if not df.empty:
        recent = df.tail(10).iloc[::-1]
        for _, row in recent.iterrows():
            log_entries.append(make_session_entry(
                module_key=row.get("module_key", ""),
                accuracy=row.get("accuracy", 0),
                date_str=str(row.get("date", ""))[:10],
                duration_seconds=row.get("duration_seconds", 0),
            ))
    else:
        log_entries.append(html.P("No games yet! Start playing 🎮",
                                  style={"color": "#A898BC", "fontWeight": "600"}))

    # Improvement tips
    tips = []
    pat = data.get("patterns", {})
    w = pat.get("weakest_module")
    if w:
        winfo = MODULE_COLORS.get(w, {"emoji": "📚"})
        tips.append(html.Div([
            html.Span(f"{winfo.get('emoji', '📚')} Needs Practice: ",
                      style={"fontWeight": "700", "color": "#4A3B5C"}),
            html.Span(f"{get_module_display_name(w)} ({per_mod.get(w, 0):.0f}%)",
                      style={"color": "#FF8A8A", "fontWeight": "700"}),
        ], style={"marginBottom": "6px"}))

    adaptive = pred.get("adaptive_difficulty_signal", {})
    for mod, sig in (adaptive or {}).items():
        minfo = MODULE_COLORS.get(mod, {"emoji": "📚"})
        col = {"upgrade": "#4CD97B", "downgrade": "#FF8A8A"}.get(sig, "#FFD966")
        lbl = {"upgrade": "Ready to Level Up! 🚀", "downgrade": "Needs Support 💪"}.get(sig, "Good Pace 👍")
        tips.append(html.Div([
            html.Span(f"{minfo.get('emoji', '📚')} {get_module_display_name(mod)}: ",
                      style={"fontWeight": "700", "color": "#4A3B5C"}),
            html.Span(lbl, style={"color": col, "fontWeight": "700"}),
        ], style={"marginBottom": "4px"}))

    bottom = dbc.Row([
        dbc.Col([
            make_feedback_area(),
            # Tips section
            html.Div([
                html.H3("💡 Tips & Growth",
                         style={"color": "#4A3B5C", "fontWeight": "800",
                                "marginBottom": "12px"}),
                html.Div(tips if tips else [
                    html.P("Keep playing to unlock tips! 🌟",
                           style={"color": "#A898BC", "fontWeight": "600"})
                ]),
            ], className="chart-card", style={"marginTop": "16px"}),
        ], width=12, lg=4),
        dbc.Col([
            make_live_panel(),
        ], width=12, lg=3),
        dbc.Col([
            html.Div([
                html.H3("📋 Recent Games",
                         style={"color": "#4A3B5C", "fontWeight": "800",
                                "marginBottom": "12px"}),
                html.Div(log_entries),
            ], className="chart-card"),
        ], width=12, lg=5),
    ], className="g-3 mt-3 mb-4")

    return header, progress, metrics, activity, charts, bottom


# ── Activity Card Click (Launch Game) ──
@callback(
    Output("feedback-content", "children"),
    Output("refresh-btn", "n_clicks", allow_duplicate=True),
    [Input(f"card-btn-{cat}", "n_clicks") for cat in ACTIVITY_CATEGORIES.keys()],
    State("student-dd", "value"),
    State("refresh-btn", "n_clicks"),
    prevent_initial_call=True,
)
def card_clicked(*args):
    # args = [click1, click2, ..., student_id, refresh_clicks]
    refresh_clicks = args[-1] or 0
    child_id = args[-2]
    
    triggered = ctx.triggered_id
    if not triggered or not child_id:
        return no_update, no_update

    module_name = triggered.replace("card-btn-", "")
    from dashboard.config.kid_theme import ACTIVITY_CATEGORIES
    cat = ACTIVITY_CATEGORIES.get(module_name, {})
    
    import time
    start_time = time.time()
    metrics = {}
    
    try:
        import subprocess
        # Some modules use Pygame, others CV. We'll use subprocess to run them securely.
        if module_name == "ball_tracking":
            subprocess.run([sys.executable, os.path.join(PROJECT_ROOT, "src", "main.py"), "--pygame"], cwd=PROJECT_ROOT)
            metrics = {"game": "ball_tracking", "mode": "pygame"}
        else:
            # We can run a short python script that imports and runs the module, logging internally.
            # But wait, we can just import and run here if we want!
            # Since the user wants to launch it, let's just do what main.py did:
            if module_name == "shape_matching":
                from modules.shape_matching.shape_game import run as run_module
            elif module_name == "empathy_training":
                from modules.empathy_training.empathy_game import run as run_module
            elif module_name == "memory_game":
                from modules.memory_game.memory_game import run as run_module
            elif module_name == "reading":
                from modules.reading.reading_game import run as run_module
            elif module_name == "grab_sort":
                from modules.grab_sort.grab_sort_game import run as run_module
            elif module_name == "whos_that":
                from modules.whos_that.whos_that_game import run as run_module
            else:
                run_module = None
            
            if run_module:
                metrics = run_module(child_id) or {}
                
    except Exception as e:
        return html.Div([
            html.Div("⚠️", style={"fontSize": "2.5rem"}),
            html.P(f"Error launching {cat.get('title')}: {str(e)}", style={"color": "#FF8A8A"})
        ]), no_update
    finally:
        # Always release camera
        try:
            from core.camera_manager import CameraManager
            CameraManager.reset_instance()
            import cv2
            cv2.destroyAllWindows()
        except:
            pass

    duration = time.time() - start_time
    
    # Log session
    try:
        from core.session_logger import SessionLogger
        from core.child_profile import ChildProfileManager
        from dashboard.dash_data import clear_cache
        
        logger = SessionLogger()
        pm = ChildProfileManager()
        
        session_id = logger.log(
            child_id=child_id,
            module_name=module_name,
            duration_seconds=duration,
            metrics=metrics
        )
        pm.add_session_to_child(child_id, session_id)
        
        # Clear cache so the dashboard will reflect the new session
        clear_cache()
    except Exception:
        pass

    return html.Div([
        html.Div("🎉", style={"fontSize": "2.5rem"}),
        html.P(f"Great job in {cat.get('title', 'Activity')}!",
               className="feedback-correct",
               style={"fontSize": "1.2rem", "fontWeight": "800",
                      "margin": "8px 0 0 0"}),
    ]), refresh_clicks + 1


# ── Camera Check Feature (REMOVED) ──
# Camera check feature has been removed from the dashboard


# ═══════════════════════════════════════════════════════════════
# RUN
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n  Smart Learning Dashboard (Kid-Friendly)")
    print("  http://localhost:8050\n")
    app.run(debug=True, host="0.0.0.0", port=8050)
