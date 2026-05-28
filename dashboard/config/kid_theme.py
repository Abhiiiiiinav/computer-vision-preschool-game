"""
Kid-Friendly Theme — Pastel Color System for Kindergarten Dashboard
=====================================================================
Bright but soft colors, playful fonts, rounded everything.
Designed for children aged 3-7.
"""

# ═══════════════════════════════════════════════════════════════
# COLOR PALETTE — Soft Pastels (not harsh on little eyes)
# ═══════════════════════════════════════════════════════════════

COLORS = {
    # Primary pastels
    "pink":        "#FF9BB3",
    "purple":      "#C4A8FF",
    "blue":        "#7EC8E3",
    "green":       "#7ED8A6",
    "yellow":      "#FFD966",
    "orange":      "#FFB87A",
    "red_soft":    "#FF8A8A",
    "teal":        "#6ECFCF",

    # Backgrounds
    "bg_primary":  "#FFF5F9",   # very soft pink-white
    "bg_card":     "#FFFFFF",
    "bg_header":   "#FFE8F0",
    "bg_sidebar":  "#F0E6FF",
    "bg_footer":   "#E8F8F0",

    # Text
    "text_dark":   "#4A3B5C",
    "text_mid":    "#7A6B8E",
    "text_light":  "#A898BC",

    # Feedback
    "correct":     "#4CD97B",
    "wrong":       "#FF8A8A",
    "star":        "#FFD700",
    "star_glow":   "#FFF3B0",

    # Shadows
    "shadow":      "rgba(180, 140, 200, 0.15)",
    "shadow_hover": "rgba(180, 140, 200, 0.3)",
}

# ═══════════════════════════════════════════════════════════════
# MODULE COLORS (kid-friendly)
# ═══════════════════════════════════════════════════════════════

MODULE_COLORS = {
    "ball_tracking":    {"color": "#7EC8E3", "emoji": "⚽", "bg": "#E3F4FC"},
    "grab_sort":        {"color": "#C4A8FF", "emoji": "🧩", "bg": "#F0E6FF"},
    "reading":          {"color": "#7ED8A6", "emoji": "📖", "bg": "#E3F8EC"},
    "empathy_training": {"color": "#FF9BB3", "emoji": "💖", "bg": "#FFE8F0"},
    "whos_that":        {"color": "#FFB87A", "emoji": "🔍", "bg": "#FFF0E0"},
    "shape_matching":   {"color": "#6ECFCF", "emoji": "🔷", "bg": "#E0F5F5"},
    "memory_game":      {"color": "#FFD966", "emoji": "🧠", "bg": "#FFF8E0"},
}

# ═══════════════════════════════════════════════════════════════
# ACTIVITY CARD CATEGORIES
# ═══════════════════════════════════════════════════════════════

ACTIVITY_CATEGORIES = {
    "ball_tracking": {
        "emoji": "⚽",
        "title": "Ball Tracking",
        "gradient": "linear-gradient(135deg, #7EC8E3 0%, #6ECFCF 100%)",
        "items": ["Throw balls to answer questions!"],
    },
    "shape_matching": {
        "emoji": "🔷",
        "title": "Shape Match",
        "gradient": "linear-gradient(135deg, #6ECFCF 0%, #7ED8A6 100%)",
        "items": ["Find shapes from the box!"],
    },
    "empathy_training": {
        "emoji": "💖",
        "title": "Empathy",
        "gradient": "linear-gradient(135deg, #FF9BB3 0%, #FFB87A 100%)",
        "items": ["Learn about emotions & feelings"],
    },
    "memory_game": {
        "emoji": "🧠",
        "title": "Memory Game",
        "gradient": "linear-gradient(135deg, #FFD966 0%, #FFB87A 100%)",
        "items": ["Find matching card pairs"],
    },
    "reading": {
        "emoji": "📖",
        "title": "Reading",
        "gradient": "linear-gradient(135deg, #7ED8A6 0%, #7EC8E3 100%)",
        "items": ["Words, letters & phonics"],
    },
    "grab_sort": {
        "emoji": "🧩",
        "title": "Grab & Sort",
        "gradient": "linear-gradient(135deg, #C4A8FF 0%, #FF9BB3 100%)",
        "items": ["Sort objects by colour & shape"],
    },
    "whos_that": {
        "emoji": "🔍",
        "title": "Who's That?",
        "gradient": "linear-gradient(135deg, #FFB87A 0%, #FF9BB3 100%)",
        "items": ["Find objects by their features"],
    },
}

# ═══════════════════════════════════════════════════════════════
# PLOTLY THEME (kid-friendly)
# ═══════════════════════════════════════════════════════════════

KID_PLOTLY_BASE = dict(
    template="plotly_white",
    plot_bgcolor="rgba(255,245,249,0.3)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(
        family="'Nunito', 'Comic Neue', 'Segoe UI', sans-serif",
        color="#4A3B5C",
        size=14,
    ),
)

KID_COLORWAY = [
    "#FF9BB3", "#7EC8E3", "#7ED8A6", "#FFD966",
    "#C4A8FF", "#FFB87A", "#6ECFCF", "#FF8A8A",
]

CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True,
    "staticPlot": False,
}

# ═══════════════════════════════════════════════════════════════
# LEVEL SYSTEM
# ═══════════════════════════════════════════════════════════════

LEVELS = [
    {"name": "Seedling 🌱",    "min_stars": 0,   "color": "#7ED8A6"},
    {"name": "Sprout 🌿",      "min_stars": 10,  "color": "#6ECFCF"},
    {"name": "Blossom 🌸",     "min_stars": 25,  "color": "#FF9BB3"},
    {"name": "Sunflower 🌻",   "min_stars": 50,  "color": "#FFD966"},
    {"name": "Rainbow 🌈",     "min_stars": 100, "color": "#C4A8FF"},
    {"name": "Superstar ⭐",   "min_stars": 200, "color": "#FFB87A"},
]


def get_level(stars: int) -> dict:
    """Get the current level based on stars earned."""
    current = LEVELS[0]
    for lvl in LEVELS:
        if stars >= lvl["min_stars"]:
            current = lvl
    return current


def get_next_level(stars: int) -> dict:
    """Get the next level to achieve."""
    for lvl in LEVELS:
        if stars < lvl["min_stars"]:
            return lvl
    return LEVELS[-1]
