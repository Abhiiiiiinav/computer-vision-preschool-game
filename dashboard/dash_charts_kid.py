"""
Kid-Friendly Chart Builders — Bright, Rounded, Fun Plotly Charts
=================================================================
Every function returns a go.Figure with pastel colors, large labels,
emoji annotations, and rounded bar shapes suitable for kindergarten.
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

from dashboard.config.kid_theme import (
    KID_PLOTLY_BASE, KID_COLORWAY, COLORS, MODULE_COLORS,
    get_level, get_next_level,
)
from dashboard.config.constants import get_module_display_name, get_module_color


def _kid_base(fig, height=320):
    """Apply kid-friendly base styling to any figure."""
    fig.update_layout(
        **KID_PLOTLY_BASE,
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        colorway=KID_COLORWAY,
    )
    return fig


def empty_kid(message="No data yet! 🎈"):
    """Friendly empty state with emoji."""
    fig = go.Figure()
    fig.update_layout(
        **KID_PLOTLY_BASE,
        height=200,
        annotations=[dict(
            text=message,
            showarrow=False,
            font=dict(size=22, color="#C4A8FF", family="Nunito, sans-serif"),
            xref="paper", yref="paper", x=0.5, y=0.5,
        )],
    )
    return fig


# ═══════════════════════════════════════════════════════════════
# 1. PROGRESS GRAPH — Simple Bar Chart (Topics vs Score)
# ═══════════════════════════════════════════════════════════════

def make_progress_bars(per_mod, theme="kids"):
    """Bright horizontal bar chart — topic scores with emoji labels."""
    if not per_mod:
        return empty_kid("Play some games first! 🎮")

    sorted_mods = sorted(per_mod.items(), key=lambda x: x[1], reverse=True)
    names = []
    vals = []
    bar_colors = []
    emojis = []

    for mk, score in sorted_mods:
        info = MODULE_COLORS.get(mk, {"color": "#C4A8FF", "emoji": "📚"})
        emoji = info["emoji"]
        display = get_module_display_name(mk)
        names.append(f"{emoji} {display}")
        vals.append(score)
        bar_colors.append(info["color"])
        emojis.append(emoji)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=names, x=vals,
        orientation="h",
        marker=dict(
            color=bar_colors,
            line=dict(color="white", width=2),
            cornerradius=12,
        ),
        text=[f"{v:.0f}%" for v in vals],
        textposition="inside",
        textfont=dict(size=16, color="white", family="Nunito, sans-serif"),
        hovertemplate="<b>%{y}</b><br>Score: %{x:.1f}%<extra></extra>",
    ))

    # Add star markers for high scores
    for i, (name, val) in enumerate(zip(names, vals)):
        if val >= 80:
            fig.add_annotation(
                x=val + 3, y=name,
                text="⭐", showarrow=False,
                font=dict(size=20),
            )

    fig.update_layout(
        xaxis=dict(
            title="Score",
            range=[0, 110],
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=14, color="#7A6B8E"),
        ),
        yaxis=dict(
            title="",
            tickfont=dict(size=15, color="#4A3B5C"),
            autorange="reversed",
        ),
        showlegend=False,
    )
    return _kid_base(fig, height=max(220, len(names) * 65))


# ═══════════════════════════════════════════════════════════════
# 2. LEARNING GROWTH — Line Chart (Days vs Improvement)
# ═══════════════════════════════════════════════════════════════

def make_learning_growth(df, theme="kids"):
    """Smooth line chart showing daily improvement with fun markers."""
    if df is None or df.empty:
        return empty_kid("Keep learning to see your growth! 📈")

    fig = go.Figure()

    # Group by date and get mean accuracy
    if "date_parsed" in df.columns:
        daily = df.groupby(df["date_parsed"].dt.date)["accuracy"].mean().reset_index()
        daily.columns = ["date", "accuracy"]
        daily = daily.sort_values("date")
    elif "date" in df.columns:
        df_copy = df.copy()
        df_copy["date_parsed"] = pd.to_datetime(df_copy["date"], errors="coerce")
        daily = df_copy.groupby(df_copy["date_parsed"].dt.date)["accuracy"].mean().reset_index()
        daily.columns = ["date", "accuracy"]
        daily = daily.sort_values("date")
    else:
        return empty_kid("Keep learning to see your growth! 📈")

    if daily.empty:
        return empty_kid("Keep learning to see your growth! 📈")

    # Main growth line
    fig.add_trace(go.Scatter(
        x=daily["date"],
        y=daily["accuracy"],
        mode="lines+markers",
        name="Your Progress",
        line=dict(color="#FF9BB3", width=4, shape="spline"),
        marker=dict(
            size=14,
            color="#FF9BB3",
            line=dict(color="white", width=3),
            symbol="circle",
        ),
        fill="tozeroy",
        fillcolor="rgba(255,155,179,0.15)",
        hovertemplate="<b>%{x|%b %d}</b><br>Score: %{y:.0f}%<extra>🌟</extra>",
    ))

    # Add milestone markers
    if len(daily) > 0:
        best_idx = daily["accuracy"].idxmax()
        best_row = daily.loc[best_idx]
        fig.add_annotation(
            x=best_row["date"], y=best_row["accuracy"],
            text="🏆 Best Day!",
            showarrow=True,
            arrowhead=0,
            arrowcolor="#FFD966",
            font=dict(size=14, color="#FFD966"),
            bgcolor="rgba(255,248,224,0.9)",
            bordercolor="#FFD966",
            borderwidth=2,
            borderpad=6,
        )

    fig.update_layout(
        xaxis=dict(
            title="",
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=13, color="#7A6B8E"),
            tickformat="%b %d",
        ),
        yaxis=dict(
            title="Score",
            range=[0, 110],
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=13, color="#7A6B8E"),
            ticksuffix="%",
        ),
        showlegend=False,
    )
    return _kid_base(fig, height=340)


# ═══════════════════════════════════════════════════════════════
# 3. CATEGORY MASTERY — Donut Chart (Module %)
# ═══════════════════════════════════════════════════════════════

def make_mastery_donut(per_mod, theme="kids"):
    """Bright donut chart with large labels — module mastery percentages."""
    if not per_mod:
        return empty_kid("Try more activities! 🎯")

    labels = []
    values = []
    colors = []

    for mk, score in per_mod.items():
        info = MODULE_COLORS.get(mk, {"color": "#C4A8FF", "emoji": "📚"})
        labels.append(f"{info['emoji']} {get_module_display_name(mk)}")
        values.append(max(score, 1))  # min 1 for visibility
        colors.append(info["color"])

    fig = go.Figure()
    fig.add_trace(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(
            colors=colors,
            line=dict(color="white", width=4),
        ),
        textinfo="label+percent",
        textfont=dict(size=13, color="#4A3B5C", family="Nunito, sans-serif"),
        textposition="outside",
        hovertemplate="<b>%{label}</b><br>Mastery: %{value:.0f}%<br>%{percent}<extra></extra>",
        pull=[0.03] * len(labels),  # slight explosion for fun
    ))

    # Center annotation
    avg_mastery = sum(per_mod.values()) / len(per_mod) if per_mod else 0
    fig.add_annotation(
        text=f"<b>{avg_mastery:.0f}%</b><br><span style='font-size:12px'>Average</span>",
        showarrow=False,
        font=dict(size=24, color="#4A3B5C"),
        xref="paper", yref="paper", x=0.5, y=0.5,
    )

    fig.update_layout(showlegend=False)
    return _kid_base(fig, height=380)


# ═══════════════════════════════════════════════════════════════
# 4. STAR REWARDS — Stars Per Day Bar Chart
# ═══════════════════════════════════════════════════════════════

def make_star_rewards(df, theme="kids"):
    """Fun bar chart showing stars earned each day."""
    if df is None or df.empty:
        return empty_kid("Earn stars by playing! ⭐")

    if "date_parsed" in df.columns:
        df_copy = df.copy()
        df_copy["day"] = df_copy["date_parsed"].dt.date
    elif "date" in df.columns:
        df_copy = df.copy()
        df_copy["date_parsed"] = pd.to_datetime(df_copy["date"], errors="coerce")
        df_copy["day"] = df_copy["date_parsed"].dt.date
    else:
        return empty_kid("Earn stars by playing! ⭐")

    # Stars = sessions where accuracy >= 70%
    df_copy["stars"] = (df_copy["accuracy"] >= 70).astype(int)
    daily_stars = df_copy.groupby("day")["stars"].sum().reset_index()
    daily_stars = daily_stars.sort_values("day").tail(14)  # last 2 weeks

    if daily_stars.empty:
        return empty_kid("Earn stars by playing! ⭐")

    # Color bars based on stars
    bar_colors = []
    for s in daily_stars["stars"]:
        if s >= 3:
            bar_colors.append("#FFD966")  # gold
        elif s >= 2:
            bar_colors.append("#7ED8A6")  # green
        elif s >= 1:
            bar_colors.append("#7EC8E3")  # blue
        else:
            bar_colors.append("#E0D0F0")  # light purple

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=daily_stars["day"],
        y=daily_stars["stars"],
        marker=dict(
            color=bar_colors,
            line=dict(color="white", width=2),
            cornerradius=10,
        ),
        text=[f"{'⭐' * int(s)}" if s > 0 else "—" for s in daily_stars["stars"]],
        textposition="outside",
        textfont=dict(size=14),
        hovertemplate="<b>%{x|%b %d}</b><br>Stars: %{y}<extra>⭐</extra>",
    ))

    fig.update_layout(
        xaxis=dict(
            title="",
            tickformat="%b %d",
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=12, color="#7A6B8E"),
        ),
        yaxis=dict(
            title="Stars Earned",
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=13, color="#7A6B8E"),
            dtick=1,
        ),
        showlegend=False,
    )
    return _kid_base(fig, height=300)


# ═══════════════════════════════════════════════════════════════
# 5. ACTIVITY HEATMAP — Weekly Activity Frequency
# ═══════════════════════════════════════════════════════════════

def make_activity_heatmap(df, theme="kids"):
    """Colorful heatmap showing when the child is most active."""
    if df is None or df.empty or "date_parsed" not in df.columns:
        return empty_kid("Play more to see patterns! 🗓️")

    try:
        h = df[["date_parsed", "module_key", "accuracy"]].copy()
        h["day_name"] = h["date_parsed"].dt.day_name()
        h["module_name"] = h["module_key"].apply(
            lambda mk: f"{MODULE_COLORS.get(mk, {}).get('emoji', '📚')} {get_module_display_name(mk)}"
        )

        agg = h.groupby(["day_name", "module_name"]).size().reset_index(name="count")
        pivot = agg.pivot(index="module_name", columns="day_name", values="count").fillna(0)

        # Reorder days
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        pivot = pivot.reindex(columns=[d for d in day_order if d in pivot.columns])

        fig = go.Figure(go.Heatmap(
            z=pivot.values,
            x=pivot.columns.tolist(),
            y=pivot.index.tolist(),
            colorscale=[
                [0.0, "#FFF5F9"],
                [0.25, "#FFE8F0"],
                [0.5, "#FF9BB3"],
                [0.75, "#C4A8FF"],
                [1.0, "#7EC8E3"],
            ],
            colorbar=dict(
                title=dict(text="Sessions", font=dict(color="#7A6B8E", size=12)),
                tickfont=dict(color="#7A6B8E", size=11),
            ),
            hovertemplate="<b>%{y}</b><br>%{x}<br>Sessions: %{z}<extra></extra>",
            xgap=4,
            ygap=4,
        ))

        fig.update_layout(
            xaxis=dict(title="", tickfont=dict(size=12, color="#7A6B8E")),
            yaxis=dict(title="", tickfont=dict(size=12, color="#4A3B5C")),
        )
        return _kid_base(fig, height=max(250, len(pivot.index) * 50))

    except Exception:
        return empty_kid("Play more to see patterns! 🗓️")


# ═══════════════════════════════════════════════════════════════
# 6. SESSION ENGAGEMENT PIE (reusable)
# ═══════════════════════════════════════════════════════════════

def make_engagement_donut(counts, theme="kids"):
    """Session distribution donut — kid-friendly version."""
    if not counts:
        return empty_kid("No sessions yet! 🎯")

    labels = []
    vals = list(counts.values())
    colors = []

    for mk in counts:
        info = MODULE_COLORS.get(mk, {"color": "#C4A8FF", "emoji": "📚"})
        labels.append(f"{info['emoji']} {get_module_display_name(mk)}")
        colors.append(info["color"])

    fig = go.Figure(go.Pie(
        labels=labels,
        values=vals,
        hole=0.5,
        marker=dict(
            colors=colors,
            line=dict(color="white", width=3),
        ),
        textinfo="percent",
        textfont=dict(size=14, color="white", family="Nunito, sans-serif"),
        hovertemplate="<b>%{label}</b><br>%{value} sessions<br>%{percent}<extra></extra>",
    ))

    total = sum(vals)
    fig.add_annotation(
        text=f"<b>{total}</b><br><span style='font-size:11px'>Total</span>",
        showarrow=False,
        font=dict(size=20, color="#4A3B5C"),
        xref="paper", yref="paper", x=0.5, y=0.5,
    )

    fig.update_layout(showlegend=False)
    return _kid_base(fig, height=260)


# ═══════════════════════════════════════════════════════════════
# 7. ACCURACY TIMELINE (kid version)
# ═══════════════════════════════════════════════════════════════

def make_accuracy_timeline_kid(df, theme="kids"):
    """Colorful accuracy timeline with module-colored lines."""
    if df is None or df.empty:
        return empty_kid("Play more games! 🎮")

    fig = go.Figure()

    for mk in df["module_key"].unique():
        m = df[df["module_key"] == mk]
        info = MODULE_COLORS.get(mk, {"color": "#C4A8FF", "emoji": "📚"})
        display = f"{info['emoji']} {get_module_display_name(mk)}"

        fig.add_trace(go.Scatter(
            x=pd.to_datetime(m["date"]),
            y=m["accuracy"],
            mode="lines+markers",
            name=display,
            line=dict(color=info["color"], width=3, shape="spline"),
            marker=dict(
                size=10,
                color=info["color"],
                line=dict(color="white", width=2),
            ),
            hovertemplate=f"<b>{display}</b><br>%{{x|%b %d}}<br>Score: %{{y:.0f}}%<extra></extra>",
        ))

    fig.update_layout(
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.05,
            xanchor="center", x=0.5,
            font=dict(size=12, color="#4A3B5C"),
        ),
        xaxis=dict(
            title="",
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=12, color="#7A6B8E"),
            tickformat="%b %d",
        ),
        yaxis=dict(
            title="Score",
            range=[0, 110],
            gridcolor="rgba(200,180,220,0.2)",
            tickfont=dict(size=12, color="#7A6B8E"),
            ticksuffix="%",
        ),
    )
    return _kid_base(fig, height=350)
