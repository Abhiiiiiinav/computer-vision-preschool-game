"""
Dash Chart Builders — Pure Plotly, no Streamlit/Altair deps.
Every function returns a go.Figure ready for dcc.Graph.
"""

import pandas as pd
import plotly.graph_objects as go

from dashboard.config.constants import get_module_display_name, get_module_color
from dashboard.config.theme import THEME_PRESETS

_BASE = dict(
    template="plotly_dark",
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#B4BEE0"),
)


def _themed(fig, theme_name="blues"):
    t = THEME_PRESETS.get(theme_name, THEME_PRESETS["blues"])
    fig.update_layout(colorway=t["plotly_colorway"])
    return fig


def empty():
    return go.Figure().update_layout(**_BASE, height=200,
        annotations=[dict(text="No data", showarrow=False,
                          font=dict(size=16, color="#78809C"))])


# ═══════════════════════════════════════════════════════════════
def make_accuracy_timeline(df, theme="blues"):
    if df is None or df.empty:
        return empty()
    fig = go.Figure()
    for mk in df["module_key"].unique():
        m = df[df["module_key"] == mk]
        dn, c = get_module_display_name(mk), get_module_color(mk)
        fig.add_trace(go.Scatter(
            x=pd.to_datetime(m["date"]), y=m["accuracy"],
            mode="lines+markers", name=dn,
            line=dict(color=c, width=2), marker=dict(size=6),
            hovertemplate=f"<b>{dn}</b><br>%{{x|%b %d}}<br>%{{y:.1f}}%<extra></extra>",
        ))
    fig.update_layout(**_BASE, height=320,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(title="", gridcolor="rgba(80,90,140,0.3)"),
        yaxis=dict(title="Accuracy (%)", gridcolor="rgba(80,90,140,0.3)", range=[0, 105]))
    return _themed(fig, theme)


# ═══════════════════════════════════════════════════════════════
def make_speed_scatter(df, theme="blues"):
    if df is None or df.empty:
        return empty()
    fig = go.Figure()
    for mk in df["module_key"].unique():
        m = df[df["module_key"] == mk]
        dn, c = get_module_display_name(mk), get_module_color(mk)
        fig.add_trace(go.Scatter(
            x=m["duration_seconds"] / 60, y=m["accuracy"],
            mode="markers", name=dn,
            marker=dict(color=c, size=10, opacity=0.8,
                        line=dict(width=1, color="rgba(255,255,255,0.3)")),
            hovertemplate=f"<b>{dn}</b><br>%{{x:.1f}} min<br>%{{y:.1f}}%<extra></extra>",
        ))
    fig.update_layout(**_BASE, height=300,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(title="Duration (min)", gridcolor="rgba(80,90,140,0.3)"),
        yaxis=dict(title="Accuracy (%)", gridcolor="rgba(80,90,140,0.3)", range=[0, 105]))
    return _themed(fig, theme)


# ═══════════════════════════════════════════════════════════════
def make_module_radar(per_mod, theme="blues"):
    if not per_mod:
        return empty()
    t = THEME_PRESETS.get(theme, THEME_PRESETS["blues"])
    cats = [get_module_display_name(k) for k in per_mod]
    vals = list(per_mod.values())
    cats.append(cats[0]); vals.append(vals[0])
    h = t["accent"].lstrip("#")
    rgba = f"rgba({int(h[0:2],16)},{int(h[2:4],16)},{int(h[4:6],16)},0.15)"
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=vals, theta=cats, fill="toself",
        fillcolor=rgba, line=dict(color=t["accent"], width=2),
        marker=dict(size=8, color=t["accent"])))
    fig.update_layout(**_BASE, height=350, showlegend=False,
        margin=dict(l=60, r=60, t=30, b=30),
        polar=dict(bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100],
                            gridcolor="rgba(80,90,140,0.3)",
                            tickfont=dict(color="#B4BEE0", size=10)),
            angularaxis=dict(gridcolor="rgba(80,90,140,0.3)",
                             tickfont=dict(color="#B4BEE0", size=11))))
    return _themed(fig, theme)


# ═══════════════════════════════════════════════════════════════
def make_module_bars(per_mod, theme="blues"):
    if not per_mod:
        return empty()
    s = sorted(per_mod.items(), key=lambda x: x[1])
    names = [get_module_display_name(k) for k, _ in s]
    vals = [v for _, v in s]
    colors = [get_module_color(k) for k, _ in s]
    fig = go.Figure(go.Bar(
        y=names, x=vals, orientation="h",
        marker=dict(color=colors), text=[f"{v:.1f}%" for v in vals],
        textposition="auto", textfont=dict(color="white", size=12)))
    fig.update_layout(**_BASE, height=max(200, len(names)*45), showlegend=False,
        margin=dict(l=0, r=10, t=10, b=0),
        xaxis=dict(title="Accuracy (%)", gridcolor="rgba(80,90,140,0.3)", range=[0, 105]),
        yaxis=dict(title=""))
    return _themed(fig, theme)


# ═══════════════════════════════════════════════════════════════
def make_engagement_pie(counts, theme="blues"):
    if not counts:
        return empty()
    labels = [get_module_display_name(k) for k in counts]
    vals = list(counts.values())
    colors = [get_module_color(k) for k in counts]
    fig = go.Figure(go.Pie(
        labels=labels, values=vals, hole=0.55,
        marker=dict(colors=colors, line=dict(color="rgba(20,22,45,1)", width=2)),
        textinfo="label+percent", textfont=dict(size=11, color="white"),
        hovertemplate="<b>%{label}</b><br>%{value} sessions<br>%{percent}<extra></extra>"))
    fig.update_layout(**_BASE, height=280, showlegend=False,
        margin=dict(l=0, r=0, t=10, b=10))
    return _themed(fig, theme)


# ═══════════════════════════════════════════════════════════════
def make_velocity(vel, theme="blues"):
    if not vel:
        return empty()
    mods, vs, cs = [], [], []
    for m, d in vel.items():
        mods.append(get_module_display_name(m))
        v = d.get("velocity", 0); vs.append(v)
        cs.append("#64DC96" if v > 0.5 else ("#FF6478" if v < -0.5 else "#FFD750"))
    fig = go.Figure(go.Bar(
        x=mods, y=vs, marker=dict(color=cs),
        text=[f"{v:+.2f}" for v in vs], textposition="outside",
        textfont=dict(color="#B4BEE0", size=11)))
    fig.update_layout(**_BASE, height=280, showlegend=False,
        margin=dict(l=0, r=0, t=30, b=0),
        xaxis=dict(title="", tickangle=-30),
        yaxis=dict(title="Pts / Session", gridcolor="rgba(80,90,140,0.3)",
                   zeroline=True, zerolinecolor="rgba(180,190,220,0.3)"))
    return _themed(fig, theme)


# ═══════════════════════════════════════════════════════════════
def make_heatmap(df, theme="blues"):
    """Activity heatmap — replaces the Altair version."""
    if df is None or df.empty or "date_parsed" not in df.columns:
        return empty()
    try:
        h = df[["date_parsed", "module_key", "accuracy"]].copy()
        h["week"] = h["date_parsed"].dt.isocalendar().week.astype(str)
        h["module_name"] = h["module_key"].apply(get_module_display_name)
        agg = h.groupby(["week", "module_name"])["accuracy"].mean().reset_index()
        pivot = agg.pivot(index="module_name", columns="week", values="accuracy")
        t = THEME_PRESETS.get(theme, THEME_PRESETS["blues"])
        fig = go.Figure(go.Heatmap(
            z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
            colorscale=[[0, "#14162D"], [1, t["accent"]]],
            colorbar=dict(title="Accuracy", tickfont=dict(color="#B4BEE0")),
            hovertemplate="Module: %{y}<br>Week: %{x}<br>Accuracy: %{z:.1f}%<extra></extra>"))
        fig.update_layout(**_BASE, height=260, margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(title="Week"), yaxis=dict(title=""))
        return fig
    except Exception:
        return empty()
