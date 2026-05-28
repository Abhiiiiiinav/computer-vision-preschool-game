"""
Theme — Design Tokens & Constants
====================================
Centralized color palette, font configuration, layout constants,
and animation durations for the Pygame-based game UI.
"""


# ─── Color Palette (RGB) ───────────────────────────────────
class Colors:
    """Child-friendly pastel color palette."""

    # Backgrounds
    BG_PRIMARY = (45, 52, 80)       # Deep navy blue
    BG_SECONDARY = (60, 70, 110)    # Slightly lighter navy
    BG_GRADIENT_TOP = (30, 36, 60)
    BG_GRADIENT_BOT = (55, 65, 100)

    # UI Elements
    HUD_BG = (35, 42, 70)
    HUD_TEXT = (220, 230, 255)
    QUESTION_BG = (50, 60, 95)
    QUESTION_TEXT = (255, 255, 255)
    PROGRESS_BG = (40, 48, 80)
    PROGRESS_FILL = (100, 220, 150)

    # Grid cells
    CELL_DEFAULT = (65, 78, 120)
    CELL_HOVER = (85, 100, 150)
    CELL_BORDER = (100, 115, 170)
    CELL_TEXT = (255, 255, 255)

    # Feedback
    CORRECT_BG = (50, 180, 100)
    CORRECT_GLOW = (80, 220, 130)
    CORRECT_TEXT = (255, 255, 255)
    INCORRECT_BG = (220, 80, 80)
    INCORRECT_GLOW = (255, 110, 110)
    INCORRECT_TEXT = (255, 255, 255)

    # Accents
    STAR_GOLD = (255, 210, 70)
    STAR_EMPTY = (80, 90, 120)
    STREAK_FIRE = (255, 140, 50)
    POINTS_FLOAT = (120, 255, 160)
    HIGHLIGHT = (255, 220, 100)

    # Bullseye target
    TARGET_OUTER = (80, 90, 140)       # Outer ring
    TARGET_MID = (100, 115, 165)       # Middle ring
    TARGET_CENTER = (140, 160, 210)    # Center dot
    TARGET_LINE = (90, 100, 150)       # Crosshair lines

    # General
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    GRAY = (150, 150, 150)
    DARK_GRAY = (80, 80, 80)
    TRANSPARENT_OVERLAY = (0, 0, 0, 160)

    # Menu screen
    MENU_BUTTON = (60, 70, 110)
    MENU_BUTTON_HOVER = (80, 95, 145)
    MENU_BUTTON_SELECTED = (80, 180, 120)
    MENU_BUTTON_TEXT = (255, 255, 255)
    MENU_BUTTON_BORDER = (100, 115, 170)
    MENU_BUTTON_SEL_BORDER = (120, 230, 160)
    INPUT_BG = (50, 58, 90)
    INPUT_BORDER = (100, 115, 170)
    INPUT_ACTIVE = (100, 180, 255)
    INPUT_TEXT = (255, 255, 255)
    INPUT_PLACEHOLDER = (120, 130, 160)
    START_BUTTON = (60, 200, 120)
    START_BUTTON_HOVER = (80, 230, 150)
    START_BUTTON_TEXT = (255, 255, 255)

    # Category badge colors
    CAT_COLORS = (230, 80, 80)
    CAT_ANIMALS = (100, 180, 255)
    CAT_FRUITS = (255, 160, 60)
    CAT_VEGETABLES = (100, 200, 100)
    CAT_ALL = (200, 160, 255)

    # Difficulty badge colors
    DIFF_EASY = (100, 220, 150)
    DIFF_MEDIUM = (255, 200, 80)
    DIFF_HARD = (255, 100, 100)

    # Input mode toggle
    INPUT_BALL = (255, 160, 60)       # Orange for ball mode
    INPUT_MOUSE = (100, 180, 255)     # Blue for mouse mode
    BALL_COLOR_RED = (230, 60, 60)
    BALL_COLOR_GREEN = (60, 200, 100)
    BALL_COLOR_BLUE = (60, 120, 230)
    BALL_COLOR_YELLOW = (250, 220, 50)

    # PiP overlay
    PIP_BORDER = (100, 220, 160)
    PIP_BG = (30, 36, 60)

    # Calibration screen
    CAL_TARGETS = [
        (255, 80, 80),    # Corner 1 — Red
        (80, 220, 80),    # Corner 2 — Green
        (80, 140, 255),   # Corner 3 — Blue
        (255, 220, 50),   # Corner 4 — Yellow
    ]
    CAL_DONE = (80, 255, 120)
    CAL_RING = (255, 255, 255)

    # Category colors (for color questions)
    COLOR_MAP = {
        "Red": (230, 60, 60),
        "Blue": (60, 120, 230),
        "Green": (60, 200, 100),
        "Yellow": (250, 220, 50),
        "Orange": (250, 160, 50),
        "Purple": (160, 80, 220),
        "Pink": (255, 140, 180),
        "White": (240, 240, 240),
        "Black": (40, 40, 40),
        "Brown": (160, 100, 60),
    }


# ─── Layout Constants ──────────────────────────────────────
class Layout:
    """Screen dimensions and element sizing."""

    # Window
    WINDOW_WIDTH = 1024
    WINDOW_HEIGHT = 768
    FPS = 60

    # HUD (top bar)
    HUD_HEIGHT = 60
    HUD_PADDING = 20

    # Question bar
    QUESTION_Y = 70
    QUESTION_HEIGHT = 80
    QUESTION_PADDING = 30

    # Grid area
    GRID_TOP = 170
    GRID_BOTTOM = 700
    GRID_LEFT = 40
    GRID_RIGHT = 984
    GRID_COLS = 3
    GRID_ROWS = 3     # Always 3x3 grid
    CELL_PADDING = 12
    CELL_RADIUS = 16   # Rounded corner radius

    # Progress bar (bottom)
    PROGRESS_Y = 720
    PROGRESS_HEIGHT = 28
    PROGRESS_MARGIN = 40

    # PiP camera overlay
    PIP_WIDTH = 240
    PIP_HEIGHT = 180
    PIP_MARGIN = 12

    # Menu screen
    MENU_TITLE_Y = 60
    MENU_NAME_Y = 160
    MENU_CATEGORY_Y = 280
    MENU_LEVEL_Y = 460
    MENU_START_Y = 660
    MENU_BUTTON_W = 160
    MENU_BUTTON_H = 55
    MENU_BUTTON_RADIUS = 12
    MENU_INPUT_W = 400
    MENU_INPUT_H = 50
    MENU_START_W = 280
    MENU_START_H = 65

    # Input mode row (between level and start)
    MENU_INPUT_MODE_Y = 560

    # Ready screen
    READY_TITLE_Y = 250
    READY_SUBTITLE_Y = 360
    READY_HINT_Y = 500

    # Game over screen
    GAMEOVER_TITLE_Y = 140
    GAMEOVER_STARS_Y = 230
    GAMEOVER_STATS_Y = 320


# ─── Font Configuration ────────────────────────────────────
class Fonts:
    """Font names and sizes. Fonts are initialized at runtime."""

    # Font families (tried in order, first available is used)
    FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]

    # Sizes
    SIZE_TITLE = 56
    SIZE_QUESTION = 38
    SIZE_OPTION = 32
    SIZE_HUD = 24
    SIZE_SMALL = 20
    SIZE_POINTS_FLOAT = 36
    SIZE_STAR = 60
    SIZE_GAMEOVER_TITLE = 64
    SIZE_GAMEOVER_STAT = 28
    SIZE_HINT = 22
    SIZE_MENU_TITLE = 52
    SIZE_MENU_LABEL = 26
    SIZE_MENU_BUTTON = 24
    SIZE_MENU_INPUT = 28
    SIZE_MENU_START = 32
    SIZE_PLAYER_HUD = 20


# ─── Animation Durations (seconds) ─────────────────────────
class Anim:
    """Timing constants for animations."""

    FEEDBACK_DURATION = 1.8
    FEEDBACK_FLASH_SPEED = 6.0    # Pulses per second
    POINTS_FLOAT_DURATION = 1.5
    POINTS_FLOAT_DISTANCE = 80    # Pixels upward
    TRANSITION_DURATION = 0.4
    HOVER_GROW = 4                # Pixels cell expands on hover
    BOUNCE_SPEED = 2.0            # Title text bounce speed
    BOUNCE_AMPLITUDE = 10         # Pixels
    STAR_SPIN_SPEED = 1.5
