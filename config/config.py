"""
Central Configuration — Interactive Vision-Based Educational Game System
=========================================================================
All tunable parameters in one place. Import this module to access settings.

Usage:
    from config.config import *
    # or
    from config import config
    print(config.CAMERA_ID)
"""

# ============================================================
# CAMERA SETTINGS
# ============================================================
CAMERA_ID = 0                       # Camera device index (0 = default)
CAMERA_WIDTH = 1280                 # Capture width (pixels)
CAMERA_HEIGHT = 720                 # Capture height (pixels)
CAMERA_FPS = 30                     # Target frames per second
CAMERA_RETRY_ATTEMPTS = 3           # Number of retries on init failure
CAMERA_RETRY_DELAY = 2.0            # Seconds between retries

# ============================================================
# DETECTION SETTINGS — HSV Color Ranges
# ============================================================
# Tune these using the trackbar UI (Day 17)
# Format: (H_min, S_min, V_min), (H_max, S_max, V_max)

HSV_RANGES = {
    "red_lower": ((0, 120, 70), (10, 255, 255)),
    "red_upper": ((170, 120, 70), (180, 255, 255)),
    "green": ((36, 50, 70), (89, 255, 255)),
    "blue": ((94, 80, 70), (126, 255, 255)),
    "yellow": ((20, 100, 100), (35, 255, 255)),
}

# BGR color mapping for drawing overlays
COLOR_BGR = {
    "red_lower": (0, 0, 255),
    "red_upper": (0, 0, 255),
    "red": (0, 0, 255),
    "green": (0, 255, 0),
    "blue": (255, 0, 0),
    "yellow": (0, 255, 255)
}

# Active ball color for detection
ACTIVE_BALL_COLOR = "red"

# ============================================================
# DETECTION SETTINGS — Processing
# ============================================================
GAUSSIAN_BLUR_KERNEL = (11, 11)     # Blur kernel size (must be odd)
MORPH_KERNEL_SIZE = (5, 5)          # Morphological operation kernel
MORPH_ITERATIONS = 2                # Erosion/dilation iterations
MIN_CONTOUR_AREA = 500              # Minimum contour area (pixels²)
MAX_CONTOUR_AREA = 50000            # Maximum contour area (pixels²)

# ============================================================
# TRACKING SETTINGS
# ============================================================
TRAJECTORY_BUFFER_SIZE = 32         # Max points in trajectory trail
SMOOTHING_WINDOW = 5                # Moving average window size
MAX_DISTANCE_BETWEEN_FRAMES = 50    # Max px movement to be same object
OCCLUSION_TOLERANCE_FRAMES = 5      # Frames to tolerate lost tracking

# ============================================================
# IMPACT DETECTION
# ============================================================
MOVING_VELOCITY_THRESHOLD = 20.0    # Min velocity (px/frame) = "moving"
IMPACT_VELOCITY_DROP = 0.3          # Velocity ratio drop = impact
DEBOUNCE_DURATION = 0.5             # Seconds to ignore after trigger

# ============================================================
# GRID SETTINGS
# ============================================================
GRID_ROWS = 3                       # Default grid rows
GRID_COLS = 3                       # Default grid columns
BOUNDARY_TOLERANCE_PCT = 0.10       # 10% boundary tolerance zone

# ============================================================
# GAME SETTINGS
# ============================================================
QUESTIONS_PER_SESSION = 10          # Questions per game session
POINTS_CORRECT = 10                 # Points for correct answer
POINTS_STREAK_BONUS = 5             # Bonus per consecutive correct
TIME_BONUS_THRESHOLD = 5.0          # Seconds — answer faster = bonus
TIME_BONUS_POINTS = 3               # Extra points for fast answer
QUESTION_DISPLAY_DURATION = 15.0    # Seconds to show each question
FEEDBACK_DISPLAY_DURATION = 2.0     # Seconds to show feedback

# ============================================================
# DIFFICULTY LEVELS
# ============================================================
DIFFICULTY = {
    "easy": {"grid": (2, 2), "timed": False, "questions": 5},
    "medium": {"grid": (3, 3), "timed": False, "questions": 10},
    "hard": {"grid": (3, 3), "timed": True, "questions": 15},
}

# ============================================================
# AUDIO SETTINGS
# ============================================================
AUDIO_ENABLED = True
AUDIO_VOLUME = 0.7                  # 0.0 to 1.0
SOUND_CORRECT = "assets/sounds/correct.wav"
SOUND_INCORRECT = "assets/sounds/incorrect.wav"
SOUND_GAME_START = "assets/sounds/game_start.wav"
SOUND_GAME_END = "assets/sounds/game_end.wav"

# ============================================================
# UI SETTINGS
# ============================================================
FONT_FAMILY = "Comic Sans MS"       # Child-friendly font
FONT_SIZE_QUESTION = 48             # Question text size
FONT_SIZE_OPTIONS = 36              # Option text size
FONT_SIZE_SCORE = 28                # Score display size
COLOR_CORRECT = (0, 255, 0)         # Green (BGR)
COLOR_INCORRECT = (0, 0, 255)       # Red (BGR)
COLOR_GRID_LINES = (255, 255, 255)  # White (BGR)
COLOR_BACKGROUND = (30, 30, 30)     # Dark grey (BGR)

# ============================================================
# FILE PATHS
# ============================================================
QUESTION_BANK_PATH = "assets/questions/"
CALIBRATION_DATA_PATH = "config/calibration_data.npz"
HOMOGRAPHY_MATRIX_PATH = "config/homography_matrix.npy"
SESSION_LOG_PATH = "logs/"
