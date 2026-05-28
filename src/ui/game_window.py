"""
PygameGameWindow — Interactive Pygame-Based Educational Game
=============================================================
A child-friendly game window using Pygame instead of OpenCV for the
simulation mode.  Integrates QuestionEngine, ScoreManager, and AudioManager.

Usage:
    from ui.game_window import PygameGameWindow
    window = PygameGameWindow(category="animals", difficulty="easy")
    window.run()
"""

import pygame
import sys
import os
import math
import time
import random
import numpy as np
from typing import Optional, Dict, List, Tuple, Any

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from ui.theme import Colors, Layout, Fonts, Anim
from game.question_engine import QuestionEngine
from game.score_manager import ScoreManager
from ui.audio_manager import AudioManager

# Detection pipeline (imported lazily for camera mode)
try:
    import cv2
    from detection.ball_detector import BallDetector
    from detection.ball_tracker import BallTracker
    from detection.impact_detector import ImpactDetector
    from camera.camera_manager import CameraManager
    from calibration.calibration_manager import CalibrationManager
    _CAMERA_AVAILABLE = True
except ImportError:
    _CAMERA_AVAILABLE = False


# ─────────────────────────────────────────────────────────────
# GAME STATES
# ─────────────────────────────────────────────────────────────
class GameState:
    MENU = "menu"
    CALIBRATION = "calibration"
    READY = "ready"
    PLAYING = "playing"
    FEEDBACK = "feedback"
    PAUSED = "paused"
    ENDED = "ended"


# ─────────────────────────────────────────────────────────────
# FLOATING POINTS PARTICLE
# ─────────────────────────────────────────────────────────────
class FloatingText:
    """Animated text that floats upward and fades out."""

    def __init__(self, text: str, x: int, y: int, color: tuple, font):
        self.text = text
        self.x = x
        self.start_y = y
        self.y = float(y)
        self.color = color
        self.font = font
        self.start_time = time.time()
        self.duration = Anim.POINTS_FLOAT_DURATION
        self.alive = True

    def update(self):
        elapsed = time.time() - self.start_time
        progress = min(elapsed / self.duration, 1.0)
        self.y = self.start_y - progress * Anim.POINTS_FLOAT_DISTANCE
        if progress >= 1.0:
            self.alive = False
        return self.alive

    def draw(self, surface):
        elapsed = time.time() - self.start_time
        progress = min(elapsed / self.duration, 1.0)
        alpha = int(255 * (1.0 - progress))
        text_surf = self.font.render(self.text, True, self.color)
        alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        alpha_surf.fill((255, 255, 255, alpha))
        text_surf = text_surf.copy()
        text_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        rect = text_surf.get_rect(center=(self.x, int(self.y)))
        surface.blit(text_surf, rect)


# ─────────────────────────────────────────────────────────────
# MAIN GAME WINDOW
# ─────────────────────────────────────────────────────────────
class PygameGameWindow:
    """Pygame-based educational game window.

    Args:
        category: Question category (colors, animals, fruits, vegetables, all).
        difficulty: Question difficulty (easy, medium, hard).
        num_questions: Number of questions per session.
        audio_enabled: Whether to play sound effects.
    """

    def __init__(
        self,
        category: str = "all",
        difficulty: str = "medium",
        num_questions: int = 10,
        audio_enabled: bool = True,
    ):
        self.category = category
        self.difficulty = difficulty
        self.num_questions = num_questions
        self.audio_enabled = audio_enabled

        # State
        self.state = GameState.MENU
        self.running = True
        self.hovered_cell = -1
        self.feedback_correct = False
        self.feedback_start = 0.0
        self.selected_cell = -1
        self.correct_cell = -1
        self.points_earned = 0
        self.precision = 1.0             # Hit precision (0.5 to 1.0)
        self.last_click_pos = (0, 0)     # Last click position
        self.question_start_time = 0.0
        self.floating_texts: List[FloatingText] = []

        # Menu state
        self.player_name: str = ""
        self.name_active: bool = True    # Name input focused by default
        self.menu_category: str = category
        self.menu_difficulty: str = difficulty
        self.menu_hovered: str = ""      # Which button is hovered
        self._menu_buttons: Dict[str, pygame.Rect] = {}  # Computed in draw

        # Input mode state
        self.input_mode: str = "mouse"   # "mouse" or "ball"
        self.ball_color: str = "red"     # Ball detection color

        # Camera pipeline (initialized when ball mode starts)
        self._camera: Optional[Any] = None
        self._detector: Optional[Any] = None
        self._tracker: Optional[Any] = None
        self._impact: Optional[Any] = None
        self._camera_surface: Optional[pygame.Surface] = None
        self._camera_active: bool = False
        self._camera_status: str = ""

        # Calibration state
        self._calibrator: Optional[Any] = None
        self._cal_points: List[Tuple[int, int]] = []
        self._cal_done: bool = False
        self._cal_done_time: float = 0.0

        # Cell layout (computed in _compute_grid)
        self.cells: List[pygame.Rect] = []
        self.cell_mapping: Dict[int, int] = {}

        # Current question data
        self.current_question: Optional[Dict[str, Any]] = None
        self.current_options: List[Dict[str, Any]] = []

        # Image cache: filename -> pygame.Surface (or None if not found)
        self._image_cache: Dict[str, Optional[pygame.Surface]] = {}
        # Project root for resolving image paths
        self._project_root = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )

    # ────────────────── INIT ──────────────────

    def _init_pygame(self):
        """Initialize Pygame display, fonts, and modules."""
        pygame.init()
        pygame.display.set_caption("Smart Learning System - Educational Game")
        self.screen = pygame.display.set_mode(
            (Layout.WINDOW_WIDTH, Layout.WINDOW_HEIGHT)
        )
        self.clock = pygame.time.Clock()

        # Fonts - try in preference order
        self._init_fonts()

        # Game logic modules
        self.question_engine = QuestionEngine()
        count = self.question_engine.load_questions(
            self.category, self.difficulty
        )
        if count > self.num_questions:
            self.question_engine._questions = (
                self.question_engine._questions[:self.num_questions]
            )
        print(f"[INFO] Loaded {min(count, self.num_questions)} questions "
              f"({self.category}/{self.difficulty})")

        self.score_manager = ScoreManager()

        # Audio
        self.audio_manager = AudioManager(enabled=self.audio_enabled)

    def _init_fonts(self):
        """Initialize fonts with fallback chain."""
        family = None
        for f in Fonts.FAMILIES:
            if pygame.font.match_font(f):
                family = f
                break
        if family is None:
            family = None  # Will use pygame's default

        self.font_title = pygame.font.SysFont(family, Fonts.SIZE_TITLE, bold=True)
        self.font_question = pygame.font.SysFont(family, Fonts.SIZE_QUESTION, bold=True)
        self.font_option = pygame.font.SysFont(family, Fonts.SIZE_OPTION)
        self.font_hud = pygame.font.SysFont(family, Fonts.SIZE_HUD)
        self.font_small = pygame.font.SysFont(family, Fonts.SIZE_SMALL)
        self.font_points = pygame.font.SysFont(family, Fonts.SIZE_POINTS_FLOAT, bold=True)
        self.font_star = pygame.font.SysFont(family, Fonts.SIZE_STAR)
        self.font_gameover_title = pygame.font.SysFont(family, Fonts.SIZE_GAMEOVER_TITLE, bold=True)
        self.font_gameover_stat = pygame.font.SysFont(family, Fonts.SIZE_GAMEOVER_STAT)
        self.font_hint = pygame.font.SysFont(family, Fonts.SIZE_HINT)

        # Menu fonts
        self.font_menu_title = pygame.font.SysFont(family, Fonts.SIZE_MENU_TITLE, bold=True)
        self.font_menu_label = pygame.font.SysFont(family, Fonts.SIZE_MENU_LABEL, bold=True)
        self.font_menu_btn = pygame.font.SysFont(family, Fonts.SIZE_MENU_BUTTON)
        self.font_menu_input = pygame.font.SysFont(family, Fonts.SIZE_MENU_INPUT)
        self.font_menu_start = pygame.font.SysFont(family, Fonts.SIZE_MENU_START, bold=True)
        self.font_player_hud = pygame.font.SysFont(family, Fonts.SIZE_PLAYER_HUD)

    # ────────────────── GRID LAYOUT ──────────────────

    def _compute_grid(self, num_options: int = 3):
        """Compute 3x3 grid cell rectangles."""
        self.cells = []
        grid_w = Layout.GRID_RIGHT - Layout.GRID_LEFT
        grid_h = Layout.GRID_BOTTOM - Layout.GRID_TOP
        padding = Layout.CELL_PADDING

        cols = Layout.GRID_COLS  # Always 3
        rows = Layout.GRID_ROWS  # Always 3

        cell_w = (grid_w - padding * (cols + 1)) // cols
        cell_h = (grid_h - padding * (rows + 1)) // rows

        for r in range(rows):
            for c in range(cols):
                x = Layout.GRID_LEFT + padding + c * (cell_w + padding)
                y = Layout.GRID_TOP + padding + r * (cell_h + padding)
                self.cells.append(pygame.Rect(x, y, cell_w, cell_h))

    # ────────────────── IMAGE LOADING ──────────────────

    def _load_option_image(self, filename: str, category: str = "") -> Optional[pygame.Surface]:
        """Load an option image from assets/images/, with caching.

        Search order:
          1. assets/images/<category>/<filename>
          2. assets/images/<filename>  (root level)
          3. Case-insensitive category folder match (e.g. Fruits vs fruits)

        Returns a scaled pygame.Surface or None if not found.
        """
        if not filename:
            return None

        cache_key = f"{category}/{filename}"
        if cache_key in self._image_cache:
            return self._image_cache[cache_key]

        images_dir = os.path.join(self._project_root, "assets", "images")

        # Build list of candidate paths
        candidates = []
        if category:
            candidates.append(os.path.join(images_dir, category, filename))
            # Case variants (e.g. "fruits" vs "Fruits")
            candidates.append(os.path.join(images_dir, category.capitalize(), filename))
            candidates.append(os.path.join(images_dir, category.lower(), filename))
        # Root level fallback
        candidates.append(os.path.join(images_dir, filename))

        # Also try .jpg/.jpeg variants if the filename is .png
        base, ext = os.path.splitext(filename)
        if ext.lower() == ".png":
            for alt_ext in [".jpg", ".jpeg"]:
                alt_name = base + alt_ext
                if category:
                    candidates.append(os.path.join(images_dir, category, alt_name))
                    candidates.append(os.path.join(images_dir, category.capitalize(), alt_name))
                candidates.append(os.path.join(images_dir, alt_name))

        for path in candidates:
            if os.path.isfile(path):
                try:
                    surf = pygame.image.load(path).convert_alpha()
                    self._image_cache[cache_key] = surf
                    return surf
                except Exception as e:
                    print(f"[GameWindow] Failed to load image {path}: {e}")
                    break

        # Not found — cache None to avoid re-checking
        self._image_cache[cache_key] = None
        return None

    def _get_scaled_image(self, surface: pygame.Surface, max_w: int, max_h: int) -> pygame.Surface:
        """Scale an image to fit within max_w x max_h while preserving aspect ratio."""
        orig_w, orig_h = surface.get_size()
        scale = min(max_w / max(orig_w, 1), max_h / max(orig_h, 1))
        new_w = max(1, int(orig_w * scale))
        new_h = max(1, int(orig_h * scale))
        return pygame.transform.smoothscale(surface, (new_w, new_h))

    # ────────────────── QUESTION LOADING ──────────────────

    def _load_next_question(self):
        """Advance to the next question."""
        q = self.question_engine.get_next_question()
        if q is None:
            self.state = GameState.ENDED
            self.audio_manager.play_game_end()
            return

        self.current_question = q
        self.current_options = q.get("options", [])
        num_opts = len(self.current_options)

        self._compute_grid()

        # Pre-load images for this question's options
        category = q.get("category", "")
        for opt in self.current_options:
            img_file = opt.get("image", "")
            if img_file:
                self._load_option_image(img_file, category)

        # Distribute options randomly across 9 cells
        self.cell_mapping = {}
        all_cells = list(range(9))  # 3x3 = 9 cells
        random.shuffle(all_cells)
        for i, opt_idx in enumerate(range(num_opts)):
            if i < len(all_cells):
                self.cell_mapping[all_cells[i]] = opt_idx

        self.hovered_cell = -1
        self.selected_cell = -1
        self.correct_cell = -1
        self.question_start_time = time.time()

    # ────────────────── DRAWING ──────────────────

    def _draw_background(self):
        """Draw gradient background."""
        for y in range(Layout.WINDOW_HEIGHT):
            t = y / Layout.WINDOW_HEIGHT
            r = int(Colors.BG_GRADIENT_TOP[0] * (1 - t) + Colors.BG_GRADIENT_BOT[0] * t)
            g = int(Colors.BG_GRADIENT_TOP[1] * (1 - t) + Colors.BG_GRADIENT_BOT[1] * t)
            b = int(Colors.BG_GRADIENT_TOP[2] * (1 - t) + Colors.BG_GRADIENT_BOT[2] * t)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (Layout.WINDOW_WIDTH, y))

    def _draw_hud(self):
        """Draw the top HUD bar: score, question progress, streak."""
        # Background bar
        hud_rect = pygame.Rect(0, 0, Layout.WINDOW_WIDTH, Layout.HUD_HEIGHT)
        pygame.draw.rect(self.screen, Colors.HUD_BG, hud_rect)
        pygame.draw.line(
            self.screen, Colors.CELL_BORDER,
            (0, Layout.HUD_HEIGHT), (Layout.WINDOW_WIDTH, Layout.HUD_HEIGHT), 2
        )

        progress = self.question_engine.get_progress()
        score = self.score_manager.get_score()
        streak = self.score_manager.get_streak()

        # Score (left)
        score_text = self.font_hud.render(f"Score: {score}", True, Colors.STAR_GOLD)
        self.screen.blit(score_text, (Layout.HUD_PADDING, 12))

        # Player name (left, below score)
        if self.player_name:
            name_text = self.font_player_hud.render(
                f"Player: {self.player_name}", True, Colors.HUD_TEXT
            )
            self.screen.blit(name_text, (Layout.HUD_PADDING, 38))

        # Question progress (center)
        q_text = self.font_hud.render(
            f"Question {progress['current']} / {progress['total']}",
            True, Colors.HUD_TEXT
        )
        q_rect = q_text.get_rect(center=(Layout.WINDOW_WIDTH // 2, 30))
        self.screen.blit(q_text, q_rect)

        # Streak (right)
        if streak > 0:
            streak_text = self.font_hud.render(
                f"Streak: {streak} ", True, Colors.STREAK_FIRE
            )
            sr = streak_text.get_rect(right=Layout.WINDOW_WIDTH - Layout.HUD_PADDING, centery=30)
            self.screen.blit(streak_text, sr)

        # Difficulty badge
        diff_color = {
            "easy": (100, 220, 150), "medium": (255, 200, 80), "hard": (255, 100, 100)
        }.get(self.difficulty, Colors.HUD_TEXT)
        diff_text = self.font_small.render(
            self.difficulty.upper(), True, diff_color
        )
        dr = diff_text.get_rect(right=Layout.WINDOW_WIDTH - Layout.HUD_PADDING, centery=50)
        self.screen.blit(diff_text, dr)

    def _draw_question_bar(self):
        """Draw the question text area."""
        if not self.current_question:
            return

        bar_rect = pygame.Rect(
            20, Layout.QUESTION_Y,
            Layout.WINDOW_WIDTH - 40, Layout.QUESTION_HEIGHT
        )
        # Rounded background
        pygame.draw.rect(self.screen, Colors.QUESTION_BG, bar_rect, border_radius=12)
        pygame.draw.rect(self.screen, Colors.CELL_BORDER, bar_rect, 2, border_radius=12)

        # Question text (centered)
        q_text = self.current_question.get("question_text", "")
        text_surf = self.font_question.render(q_text, True, Colors.QUESTION_TEXT)
        text_rect = text_surf.get_rect(center=bar_rect.center)
        self.screen.blit(text_surf, text_rect)

    def _is_color_question(self) -> bool:
        """Check if the current question is a color-identification question."""
        return (
            self.current_question is not None
            and self.current_question.get("category") == "colors"
        )

    def _get_option_color_rgb(self, option: Dict) -> Optional[Tuple[int, int, int]]:
        """Get the RGB color for a color option, using COLOR_MAP or JSON 'color' field."""
        text = option.get("text", "")
        if text in Colors.COLOR_MAP:
            return Colors.COLOR_MAP[text]
        # Fallback: JSON 'color' field is BGR (OpenCV convention) → convert to RGB
        bgr = option.get("color")
        if bgr and len(bgr) == 3:
            return (bgr[2], bgr[1], bgr[0])
        return None

    def _draw_cells(self):
        """Draw all 9 grid cells — active ones with options, empty ones dimmed."""
        is_color_q = self._is_color_question()

        for cell_idx, rect in enumerate(self.cells):
            has_option = cell_idx in self.cell_mapping
            is_hovered = (cell_idx == self.hovered_cell)

            if not has_option:
                # Empty cell — draw dimmed
                dim_color = (50, 55, 80)
                pygame.draw.rect(self.screen, dim_color, rect, border_radius=Layout.CELL_RADIUS)
                pygame.draw.rect(self.screen, (60, 68, 100), rect, 2, border_radius=Layout.CELL_RADIUS)
                # Cell number (small hint)
                num_text = self.font_small.render(str(cell_idx + 1), True, (70, 78, 110))
                self.screen.blit(num_text, (rect.x + 10, rect.y + 8))
                continue

            opt_idx = self.cell_mapping[cell_idx]
            if opt_idx >= len(self.current_options):
                continue

            option = self.current_options[opt_idx]

            # ── Determine cell background color ──
            # For color questions, fill with the actual option color
            option_rgb = self._get_option_color_rgb(option) if is_color_q else None

            if self.state == GameState.FEEDBACK:
                if cell_idx == self.selected_cell and self.feedback_correct:
                    bg_color = self._pulse_color(Colors.CORRECT_BG, Colors.CORRECT_GLOW)
                elif cell_idx == self.selected_cell and not self.feedback_correct:
                    bg_color = self._pulse_color(Colors.INCORRECT_BG, Colors.INCORRECT_GLOW)
                elif cell_idx == self.correct_cell and not self.feedback_correct:
                    bg_color = Colors.CORRECT_BG
                else:
                    bg_color = option_rgb if option_rgb else Colors.CELL_DEFAULT
            elif is_hovered:
                if option_rgb:
                    # Brighten the color on hover
                    bg_color = tuple(min(c + 30, 255) for c in option_rgb)
                else:
                    bg_color = Colors.CELL_HOVER
            else:
                bg_color = option_rgb if option_rgb else Colors.CELL_DEFAULT

            # Expand on hover
            draw_rect = rect.copy()
            if is_hovered and self.state == GameState.PLAYING:
                draw_rect.inflate_ip(Anim.HOVER_GROW * 2, Anim.HOVER_GROW * 2)

            # Draw cell
            pygame.draw.rect(self.screen, bg_color, draw_rect, border_radius=Layout.CELL_RADIUS)
            border_color = Colors.CORRECT_GLOW if (
                cell_idx == self.correct_cell and self.state == GameState.FEEDBACK
            ) else Colors.WHITE if is_color_q else Colors.CELL_BORDER
            border_width = 4 if is_color_q else 3
            pygame.draw.rect(
                self.screen, border_color, draw_rect, border_width, border_radius=Layout.CELL_RADIUS
            )

            # Draw option content
            self._draw_option_content(option, draw_rect, cell_idx, is_color_q)

    def _draw_option_content(self, option: Dict, rect: pygame.Rect, cell_idx: int, is_color_q: bool = False):
        """Draw the image + text label inside a cell.

        For color questions: no target, no text — the cell background IS the answer.
        For other categories: image (if available) + text label below it.
        Falls back to bullseye target + text if no image is found.
        """
        text = option.get("text", "?")

        if is_color_q:
            # Color question — cell is already filled with color in _draw_cells.
            self._draw_target_on_color(rect)
            num_text = self.font_small.render(
                str(cell_idx + 1), True, Colors.WHITE
            )
            self.screen.blit(num_text, (rect.x + 10, rect.y + 8))
            return

        # Try to load the image for this option
        img_file = option.get("image", "")
        category = self.current_question.get("category", "") if self.current_question else ""
        img_surface = self._load_option_image(img_file, category) if img_file else None

        if img_surface:
            # ── Image + text mode ──
            padding = 10
            # Reserve space: image takes top 65%, text takes bottom 35%
            img_area_h = int((rect.h - padding * 2) * 0.65)
            text_area_y = rect.y + padding + img_area_h + 4
            img_area_w = rect.w - padding * 2

            # Scale image to fit
            scaled = self._get_scaled_image(img_surface, img_area_w, img_area_h)
            img_rect = scaled.get_rect(
                centerx=rect.centerx,
                centery=rect.y + padding + img_area_h // 2
            )
            self.screen.blit(scaled, img_rect)

            # Text label below the image
            label = self.font_small.render(text, True, Colors.CELL_TEXT)
            label_rect = label.get_rect(centerx=rect.centerx, y=text_area_y)
            self.screen.blit(label, label_rect)
        else:
            # ── Fallback: bullseye target + text ──
            self._draw_target(rect)
            label = self.font_option.render(text, True, Colors.CELL_TEXT)
            label_rect = label.get_rect(center=(rect.centerx, rect.centery))
            self.screen.blit(label, label_rect)

        # Cell number hint (small, top-left)
        num_text = self.font_small.render(
            str(cell_idx + 1), True, (*Colors.CELL_BORDER, )
        )
        self.screen.blit(num_text, (rect.x + 10, rect.y + 8))

    def _draw_target(self, rect: pygame.Rect):
        """Draw a bullseye target (3 concentric rings + crosshair) inside a cell."""
        cx, cy = rect.centerx, rect.centery
        max_radius = min(rect.width, rect.height) // 2 - 15

        if max_radius < 20:
            return

        # Three concentric rings
        # Outer ring (50% zone)
        pygame.draw.circle(self.screen, Colors.TARGET_OUTER, (cx, cy), max_radius, 2)
        # Middle ring (75% zone)
        mid_radius = int(max_radius * 0.6)
        pygame.draw.circle(self.screen, Colors.TARGET_MID, (cx, cy), mid_radius, 2)
        # Center ring (100% zone)
        center_radius = int(max_radius * 0.25)
        pygame.draw.circle(self.screen, Colors.TARGET_CENTER, (cx, cy), center_radius, 2)
        # Center dot
        pygame.draw.circle(self.screen, Colors.TARGET_CENTER, (cx, cy), 4)

        # Crosshair lines (subtle)
        pygame.draw.line(self.screen, Colors.TARGET_LINE,
                         (cx - max_radius, cy), (cx + max_radius, cy), 1)
        pygame.draw.line(self.screen, Colors.TARGET_LINE,
                         (cx, cy - max_radius), (cx, cy + max_radius), 1)

    def _draw_target_on_color(self, rect: pygame.Rect):
        """Draw a white bullseye target visible on colored cell backgrounds.

        Uses semi-transparent white for rings and crosshair, so the color
        underneath remains clearly visible while the target overlay is sharp.
        """
        cx, cy = rect.centerx, rect.centery
        max_radius = min(rect.width, rect.height) // 2 - 15

        if max_radius < 20:
            return

        # Use a semi-transparent overlay for the target
        overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        # Offset center to overlay-local coordinates
        ox = rect.width // 2
        oy = rect.height // 2

        white_semi = (255, 255, 255, 100)   # Semi-transparent white
        white_bright = (255, 255, 255, 180)  # Brighter white for center

        # Three concentric rings
        pygame.draw.circle(overlay, white_semi, (ox, oy), max_radius, 2)
        mid_radius = int(max_radius * 0.6)
        pygame.draw.circle(overlay, white_semi, (ox, oy), mid_radius, 2)
        center_radius = int(max_radius * 0.25)
        pygame.draw.circle(overlay, white_bright, (ox, oy), center_radius, 2)
        # Center dot
        pygame.draw.circle(overlay, white_bright, (ox, oy), 5)

        # Crosshair lines
        pygame.draw.line(overlay, white_semi,
                         (ox - max_radius, oy), (ox + max_radius, oy), 1)
        pygame.draw.line(overlay, white_semi,
                         (ox, oy - max_radius), (ox, oy + max_radius), 1)

        self.screen.blit(overlay, (rect.x, rect.y))

    def _draw_progress_bar(self):
        """Draw the bottom progress bar."""
        progress = self.question_engine.get_progress()
        total = progress["total"]
        current = progress["current"]
        if total == 0:
            return

        bar_x = Layout.PROGRESS_MARGIN
        bar_w = Layout.WINDOW_WIDTH - 2 * Layout.PROGRESS_MARGIN
        bar_rect = pygame.Rect(bar_x, Layout.PROGRESS_Y, bar_w, Layout.PROGRESS_HEIGHT)

        # Background
        pygame.draw.rect(
            self.screen, Colors.PROGRESS_BG, bar_rect, border_radius=Layout.PROGRESS_HEIGHT // 2
        )

        # Fill
        fill_w = int(bar_w * current / total)
        if fill_w > 0:
            fill_rect = pygame.Rect(bar_x, Layout.PROGRESS_Y, fill_w, Layout.PROGRESS_HEIGHT)
            pygame.draw.rect(
                self.screen, Colors.PROGRESS_FILL, fill_rect,
                border_radius=Layout.PROGRESS_HEIGHT // 2
            )

        # Text
        pct_text = self.font_small.render(
            f"{current}/{total}", True, Colors.WHITE
        )
        pct_rect = pct_text.get_rect(center=bar_rect.center)
        self.screen.blit(pct_text, pct_rect)

    def _draw_floating_texts(self):
        """Draw and update all floating text particles."""
        alive = []
        for ft in self.floating_texts:
            if ft.update():
                ft.draw(self.screen)
                alive.append(ft)
        self.floating_texts = alive

    # ────────────────── SCREEN: MENU ──────────────────

    CATEGORIES = [
        ("colors", "Colors", "\U0001f3a8"),
        ("animals", "Animals", "\U0001f43e"),
        ("fruits", "Fruits", "\U0001f34e"),
        ("vegetables", "Veggies", "\U0001f955"),
        ("all", "All", "\U0001f4da"),
    ]
    DIFFICULTIES = [
        ("easy", "Easy", Colors.DIFF_EASY),
        ("medium", "Medium", Colors.DIFF_MEDIUM),
        ("hard", "Hard", Colors.DIFF_HARD),
    ]
    CAT_BADGE_COLORS = {
        "colors": Colors.CAT_COLORS,
        "animals": Colors.CAT_ANIMALS,
        "fruits": Colors.CAT_FRUITS,
        "vegetables": Colors.CAT_VEGETABLES,
        "all": Colors.CAT_ALL,
    }

    def _draw_menu_screen(self):
        """Draw the category/difficulty/name selection menu."""
        self._draw_background()
        self._menu_buttons.clear()
        cx = Layout.WINDOW_WIDTH // 2
        t = time.time()

        # ── Title with bounce ──
        bounce_y = int(math.sin(t * Anim.BOUNCE_SPEED) * 6)
        title = self.font_menu_title.render("Smart Learning System", True, Colors.STAR_GOLD)
        title_rect = title.get_rect(center=(cx, Layout.MENU_TITLE_Y + bounce_y))
        self.screen.blit(title, title_rect)

        subtitle = self.font_hud.render("Configure Your Game", True, Colors.HUD_TEXT)
        sub_rect = subtitle.get_rect(center=(cx, Layout.MENU_TITLE_Y + 50))
        self.screen.blit(subtitle, sub_rect)

        # ── Player Name Input ──
        lbl = self.font_menu_label.render("Player Name", True, Colors.WHITE)
        lbl_rect = lbl.get_rect(center=(cx, Layout.MENU_NAME_Y))
        self.screen.blit(lbl, lbl_rect)

        inp_x = cx - Layout.MENU_INPUT_W // 2
        inp_y = Layout.MENU_NAME_Y + 20
        inp_rect = pygame.Rect(inp_x, inp_y, Layout.MENU_INPUT_W, Layout.MENU_INPUT_H)
        border_color = Colors.INPUT_ACTIVE if self.name_active else Colors.INPUT_BORDER
        pygame.draw.rect(self.screen, Colors.INPUT_BG, inp_rect, border_radius=10)
        pygame.draw.rect(self.screen, border_color, inp_rect, 2, border_radius=10)
        self._menu_buttons["name_input"] = inp_rect

        if self.player_name:
            name_surf = self.font_menu_input.render(self.player_name, True, Colors.INPUT_TEXT)
        else:
            name_surf = self.font_menu_input.render("Enter your name...", True, Colors.INPUT_PLACEHOLDER)
        name_r = name_surf.get_rect(midleft=(inp_x + 15, inp_rect.centery))
        self.screen.blit(name_surf, name_r)

        # Blinking cursor
        if self.name_active and int(t * 2) % 2 == 0:
            cursor_x = name_r.right + 3 if self.player_name else inp_x + 15
            pygame.draw.line(self.screen, Colors.INPUT_TEXT,
                             (cursor_x, inp_rect.top + 10), (cursor_x, inp_rect.bottom - 10), 2)

        # ── Category Selection ──
        lbl2 = self.font_menu_label.render("Category", True, Colors.WHITE)
        lbl2_rect = lbl2.get_rect(center=(cx, Layout.MENU_CATEGORY_Y))
        self.screen.blit(lbl2, lbl2_rect)

        num_cats = len(self.CATEGORIES)
        total_w = num_cats * Layout.MENU_BUTTON_W + (num_cats - 1) * 12
        start_x = cx - total_w // 2
        btn_y = Layout.MENU_CATEGORY_Y + 25

        for i, (cat_id, cat_label, cat_icon) in enumerate(self.CATEGORIES):
            bx = start_x + i * (Layout.MENU_BUTTON_W + 12)
            btn_rect = pygame.Rect(bx, btn_y, Layout.MENU_BUTTON_W, Layout.MENU_BUTTON_H)
            self._menu_buttons[f"cat_{cat_id}"] = btn_rect

            is_selected = (self.menu_category == cat_id)
            is_hovered = (self.menu_hovered == f"cat_{cat_id}")

            if is_selected:
                bg = Colors.MENU_BUTTON_SELECTED
                border = Colors.MENU_BUTTON_SEL_BORDER
            elif is_hovered:
                bg = Colors.MENU_BUTTON_HOVER
                border = Colors.MENU_BUTTON_BORDER
            else:
                bg = Colors.MENU_BUTTON
                border = Colors.MENU_BUTTON_BORDER

            pygame.draw.rect(self.screen, bg, btn_rect, border_radius=Layout.MENU_BUTTON_RADIUS)
            pygame.draw.rect(self.screen, border, btn_rect, 2, border_radius=Layout.MENU_BUTTON_RADIUS)

            # Color badge dot
            badge_color = self.CAT_BADGE_COLORS.get(cat_id, Colors.GRAY)
            pygame.draw.circle(self.screen, badge_color,
                               (btn_rect.centerx, btn_rect.centery - 8), 8)
            pygame.draw.circle(self.screen, Colors.WHITE,
                               (btn_rect.centerx, btn_rect.centery - 8), 8, 1)

            # Label
            btn_text = self.font_menu_btn.render(cat_label, True, Colors.MENU_BUTTON_TEXT)
            btn_text_rect = btn_text.get_rect(center=(btn_rect.centerx, btn_rect.centery + 14))
            self.screen.blit(btn_text, btn_text_rect)

        # ── Difficulty / Level Selection ──
        lbl3 = self.font_menu_label.render("Level", True, Colors.WHITE)
        lbl3_rect = lbl3.get_rect(center=(cx, Layout.MENU_LEVEL_Y))
        self.screen.blit(lbl3, lbl3_rect)

        num_diff = len(self.DIFFICULTIES)
        diff_btn_w = 200
        diff_total_w = num_diff * diff_btn_w + (num_diff - 1) * 20
        diff_start_x = cx - diff_total_w // 2
        diff_y = Layout.MENU_LEVEL_Y + 25

        for i, (diff_id, diff_label, diff_color) in enumerate(self.DIFFICULTIES):
            dx = diff_start_x + i * (diff_btn_w + 20)
            diff_rect = pygame.Rect(dx, diff_y, diff_btn_w, Layout.MENU_BUTTON_H)
            self._menu_buttons[f"diff_{diff_id}"] = diff_rect

            is_selected = (self.menu_difficulty == diff_id)
            is_hovered = (self.menu_hovered == f"diff_{diff_id}")

            if is_selected:
                bg = diff_color
                border = Colors.WHITE
            elif is_hovered:
                bg = Colors.MENU_BUTTON_HOVER
                border = diff_color
            else:
                bg = Colors.MENU_BUTTON
                border = diff_color

            pygame.draw.rect(self.screen, bg, diff_rect, border_radius=Layout.MENU_BUTTON_RADIUS)
            pygame.draw.rect(self.screen, border, diff_rect, 2, border_radius=Layout.MENU_BUTTON_RADIUS)

            text_color = Colors.BLACK if is_selected else diff_color
            d_text = self.font_menu_btn.render(diff_label, True, text_color)
            d_rect = d_text.get_rect(center=diff_rect.center)
            self.screen.blit(d_text, d_rect)

        # ── Input Mode Toggle (Ball / Mouse) ──
        lbl4 = self.font_menu_label.render("Input Mode", True, Colors.WHITE)
        lbl4_rect = lbl4.get_rect(center=(cx, Layout.MENU_INPUT_MODE_Y))
        self.screen.blit(lbl4, lbl4_rect)

        mode_btn_w = 180
        mode_gap = 20
        total_mode_w = 2 * mode_btn_w + mode_gap
        mode_start_x = cx - total_mode_w // 2
        mode_y = Layout.MENU_INPUT_MODE_Y + 25

        for i, (mode_id, mode_label, mode_icon, mode_color) in enumerate([
            ("mouse", "Mouse", "\U0001f5b1", Colors.INPUT_MOUSE),
            ("ball", "Ball", "\U0001f3af", Colors.INPUT_BALL),
        ]):
            mx = mode_start_x + i * (mode_btn_w + mode_gap)
            mode_rect = pygame.Rect(mx, mode_y, mode_btn_w, Layout.MENU_BUTTON_H)
            self._menu_buttons[f"input_{mode_id}"] = mode_rect

            is_sel = (self.input_mode == mode_id)
            is_hov = (self.menu_hovered == f"input_{mode_id}")

            if is_sel:
                bg = mode_color
                border = Colors.WHITE
            elif is_hov:
                bg = Colors.MENU_BUTTON_HOVER
                border = mode_color
            else:
                bg = Colors.MENU_BUTTON
                border = mode_color

            pygame.draw.rect(self.screen, bg, mode_rect,
                             border_radius=Layout.MENU_BUTTON_RADIUS)
            pygame.draw.rect(self.screen, border, mode_rect, 2,
                             border_radius=Layout.MENU_BUTTON_RADIUS)

            text_color = Colors.BLACK if is_sel else mode_color
            mt = self.font_menu_btn.render(mode_label, True, text_color)
            mt_rect = mt.get_rect(center=mode_rect.center)
            self.screen.blit(mt, mt_rect)

        # Ball color selector (only when ball mode)
        if self.input_mode == "ball":
            ball_colors = [
                ("red", Colors.BALL_COLOR_RED),
                ("green", Colors.BALL_COLOR_GREEN),
                ("blue", Colors.BALL_COLOR_BLUE),
                ("yellow", Colors.BALL_COLOR_YELLOW),
            ]
            bc_y = mode_y + Layout.MENU_BUTTON_H + 8
            bc_size = 30
            bc_gap = 16
            bc_total = len(ball_colors) * bc_size + (len(ball_colors) - 1) * bc_gap
            bc_start = cx - bc_total // 2

            lbl5 = self.font_small.render("Ball Color:", True, Colors.GRAY)
            lbl5_rect = lbl5.get_rect(midright=(bc_start - 10, bc_y + bc_size // 2))
            self.screen.blit(lbl5, lbl5_rect)

            for j, (bc_id, bc_rgb) in enumerate(ball_colors):
                bcx = bc_start + j * (bc_size + bc_gap)
                bc_rect = pygame.Rect(bcx, bc_y, bc_size, bc_size)
                self._menu_buttons[f"bc_{bc_id}"] = bc_rect

                pygame.draw.rect(self.screen, bc_rgb, bc_rect, border_radius=6)
                if self.ball_color == bc_id:
                    pygame.draw.rect(self.screen, Colors.WHITE, bc_rect, 3, border_radius=6)
                else:
                    pygame.draw.rect(self.screen, Colors.DARK_GRAY, bc_rect, 1, border_radius=6)

            if not _CAMERA_AVAILABLE:
                warn = self.font_small.render(
                    "(Camera libs not installed)", True, Colors.DIFF_HARD
                )
                warn_rect = warn.get_rect(center=(cx, bc_y + bc_size + 16))
                self.screen.blit(warn, warn_rect)

        # ── Start Game Button ──
        start_rect = pygame.Rect(
            cx - Layout.MENU_START_W // 2, Layout.MENU_START_Y,
            Layout.MENU_START_W, Layout.MENU_START_H
        )
        self._menu_buttons["start"] = start_rect

        is_start_hovered = (self.menu_hovered == "start")
        start_bg = Colors.START_BUTTON_HOVER if is_start_hovered else Colors.START_BUTTON
        # Subtle pulse
        pulse = int(10 * math.sin(t * 3))
        draw_start = start_rect.inflate(pulse, pulse // 2)
        pygame.draw.rect(self.screen, start_bg, draw_start, border_radius=16)
        pygame.draw.rect(self.screen, Colors.WHITE, draw_start, 3, border_radius=16)

        start_text = self.font_menu_start.render("Start Game", True, Colors.START_BUTTON_TEXT)
        start_text_rect = start_text.get_rect(center=draw_start.center)
        self.screen.blit(start_text, start_text_rect)

        # ── Bottom hint ──
        hint = self.font_small.render(
            "Click to select  |  Type your name  |  Press ENTER to start",
            True, Colors.GRAY
        )
        hint_rect = hint.get_rect(center=(cx, Layout.WINDOW_HEIGHT - 30))
        self.screen.blit(hint, hint_rect)

    def _handle_menu_click(self, pos: Tuple[int, int]):
        """Handle mouse click on menu buttons."""
        # Name input focus
        name_rect = self._menu_buttons.get("name_input")
        if name_rect and name_rect.collidepoint(pos):
            self.name_active = True
            return
        else:
            self.name_active = False

        # Category buttons
        for cat_id, _, _ in self.CATEGORIES:
            rect = self._menu_buttons.get(f"cat_{cat_id}")
            if rect and rect.collidepoint(pos):
                self.menu_category = cat_id
                return

        # Difficulty buttons
        for diff_id, _, _ in self.DIFFICULTIES:
            rect = self._menu_buttons.get(f"diff_{diff_id}")
            if rect and rect.collidepoint(pos):
                self.menu_difficulty = diff_id
                return

        # Input mode buttons
        for mode_id in ["mouse", "ball"]:
            rect = self._menu_buttons.get(f"input_{mode_id}")
            if rect and rect.collidepoint(pos):
                self.input_mode = mode_id
                return

        # Ball color buttons
        for bc_id in ["red", "green", "blue", "yellow"]:
            rect = self._menu_buttons.get(f"bc_{bc_id}")
            if rect and rect.collidepoint(pos):
                self.ball_color = bc_id
                return

        # Start button
        start_rect = self._menu_buttons.get("start")
        if start_rect and start_rect.collidepoint(pos):
            self._start_from_menu()
            return

    def _handle_menu_hover(self, pos: Tuple[int, int]):
        """Update hover state for menu buttons."""
        self.menu_hovered = ""
        for key, rect in self._menu_buttons.items():
            if key != "name_input" and rect.collidepoint(pos):
                self.menu_hovered = key
                break

    def _handle_menu_key(self, key, unicode_char: str):
        """Handle keyboard input on the menu screen."""
        if key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
            self._start_from_menu()
            return
        if key == pygame.K_TAB:
            self.name_active = not self.name_active
            return

        if self.name_active:
            if key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif len(self.player_name) < 20 and unicode_char.isprintable() and unicode_char:
                self.player_name += unicode_char

    def _start_from_menu(self):
        """Apply menu selections and transition to READY screen."""
        self.category = self.menu_category
        self.difficulty = self.menu_difficulty

        # Reload questions with new settings
        self.question_engine = QuestionEngine()
        count = self.question_engine.load_questions(self.category, self.difficulty)
        if count > self.num_questions:
            self.question_engine._questions = (
                self.question_engine._questions[:self.num_questions]
            )
        self.score_manager.reset()
        self.floating_texts.clear()

        # Initialize camera pipeline if ball mode
        if self.input_mode == "ball":
            self._init_camera_pipeline()
            if self._camera_active:
                # Try to load saved calibration
                self._calibrator = CalibrationManager()
                if self._calibrator.load():
                    print("[INFO] Loaded saved calibration.")
                    self._cal_done = True
                    self.state = GameState.READY
                else:
                    # Need calibration → show calibration screen
                    self._cal_points = []
                    self._cal_done = False
                    self.state = GameState.CALIBRATION
                    print("[INFO] No calibration found. Starting setup...")
            else:
                # Camera failed — show calibration screen with error
                self._cal_points = []
                self._cal_done = False
                self.state = GameState.CALIBRATION
        else:
            self._cleanup_camera()
            self.state = GameState.READY

        mode_str = f"Ball ({self.ball_color})" if self.input_mode == "ball" else "Mouse"
        print(f"[INFO] Player: {self.player_name or 'Anonymous'} | "
              f"Category: {self.category} | Difficulty: {self.difficulty} | "
              f"Input: {mode_str}")

        self.audio_manager.play_game_start()

    # ────────────────── CAMERA PIPELINE ──────────────────

    def _init_camera_pipeline(self):
        """Initialize camera + detection pipeline for ball mode."""
        if not _CAMERA_AVAILABLE:
            print("[WARN] Camera libraries not available. Falling back to mouse.")
            self.input_mode = "mouse"
            self._camera_status = "No camera libs"
            return

        self._cleanup_camera()  # Clean up any previous

        try:
            self._camera = CameraManager(camera_id=0, width=640, height=480)
            self._detector = BallDetector(active_color=self.ball_color)
            self._tracker = BallTracker()
            self._impact = ImpactDetector()
            self._camera_active = True
            self._camera_status = "Active"
            print(f"[INFO] Camera pipeline initialized. Detecting {self.ball_color} ball.")
        except Exception as e:
            print(f"[WARN] Camera init failed: {e}. Falling back to mouse.")
            self.input_mode = "mouse"
            self._camera_active = False
            self._camera_status = f"Error: {e}"

    def _cleanup_camera(self):
        """Release camera resources."""
        if self._camera is not None:
            try:
                self._camera.release()
            except Exception:
                pass
            self._camera = None
        self._detector = None
        self._tracker = None
        self._impact = None
        self._camera_active = False
        self._camera_surface = None

    def _process_camera_frame(self):
        """Read camera, detect ball, check impact, select cell."""
        if not self._camera_active or self._camera is None:
            return

        frame = self._camera.read_frame()
        if frame is None:
            return

        # Detection
        result = self._detector.detect(frame)

        if result:
            centroid, radius, contour = result
            pos = self._tracker.update(centroid)
            velocity = self._tracker.get_velocity()

            # Draw detection overlay on frame
            frame = self._detector.draw_detection(frame, centroid, radius)
            frame = self._tracker.draw_trajectory(frame)

            # Check impact
            if self._impact.check(velocity, pos):
                impact_pos = self._impact.get_impact_position()
                if impact_pos:
                    cell_idx = self._map_camera_to_grid(impact_pos, frame.shape)
                    if cell_idx >= 0 and cell_idx in self.cell_mapping:
                        print(f"  \U0001f4a5 Ball impact at {impact_pos} → cell {cell_idx}")
                        self._answer_selected(cell_idx, None)
        else:
            self._tracker.update(None)

        # Convert frame to Pygame surface for PiP
        self._update_pip_surface(frame)

    def _map_camera_to_grid(self, camera_pos: Tuple[int, int],
                            frame_shape: tuple) -> int:
        """Map camera pixel position to Pygame grid cell index.

        Uses homography transform if calibrated, else proportional mapping.
        """
        # Use calibrated homography if available
        if (self._calibrator is not None and
                self._calibrator.is_calibrated()):
            result = self._calibrator.transform_point(
                float(camera_pos[0]), float(camera_pos[1])
            )
            if result:
                gx, gy = int(result[0]), int(result[1])
                return self._get_cell_at_pos((gx, gy))

        # Fallback: proportional mapping
        cam_h, cam_w = frame_shape[:2]
        cx, cy = camera_pos

        nx = cx / cam_w
        ny = cy / cam_h

        grid_w = Layout.GRID_RIGHT - Layout.GRID_LEFT
        grid_h = Layout.GRID_BOTTOM - Layout.GRID_TOP
        gx = Layout.GRID_LEFT + int(nx * grid_w)
        gy = Layout.GRID_TOP + int(ny * grid_h)

        # Find which cell this falls in
        return self._get_cell_at_pos((gx, gy))

    def _update_pip_surface(self, frame):
        """Convert OpenCV BGR frame to Pygame surface for PiP."""
        if frame is None:
            return
        # Resize
        small = cv2.resize(frame, (Layout.PIP_WIDTH, Layout.PIP_HEIGHT))
        # BGR → RGB
        small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        # Numpy → Pygame surface
        self._camera_surface = pygame.surfarray.make_surface(
            np.transpose(small, (1, 0, 2))
        )

    def _draw_camera_pip(self):
        """Draw the picture-in-picture camera overlay."""
        if self._camera_surface is None:
            return

        pip_x = Layout.WINDOW_WIDTH - Layout.PIP_WIDTH - Layout.PIP_MARGIN
        pip_y = Layout.WINDOW_HEIGHT - Layout.PIP_HEIGHT - Layout.PIP_MARGIN - 35

        # Border
        border_rect = pygame.Rect(
            pip_x - 3, pip_y - 3,
            Layout.PIP_WIDTH + 6, Layout.PIP_HEIGHT + 6
        )
        pygame.draw.rect(self.screen, Colors.PIP_BORDER, border_rect,
                         border_radius=8)
        pygame.draw.rect(self.screen, Colors.PIP_BG, border_rect, 0,
                         border_radius=8)

        self.screen.blit(self._camera_surface, (pip_x, pip_y))

        # Label
        lbl = self.font_small.render(
            f"Camera ({self.ball_color})", True, Colors.PIP_BORDER
        )
        lbl_rect = lbl.get_rect(
            center=(pip_x + Layout.PIP_WIDTH // 2, pip_y + Layout.PIP_HEIGHT + 14)
        )
        self.screen.blit(lbl, lbl_rect)

        # Tracking indicator
        if self._tracker and self._tracker.is_tracking():
            pygame.draw.circle(
                self.screen, Colors.PROGRESS_FILL,
                (pip_x + Layout.PIP_WIDTH - 10, pip_y + 10), 6
            )
        else:
            pygame.draw.circle(
                self.screen, Colors.DIFF_HARD,
                (pip_x + Layout.PIP_WIDTH - 10, pip_y + 10), 6
            )

    # ────────────────── SCREEN: CALIBRATION ──────────────────

    # Corner labels for the calibration targets
    _CAL_LABELS = ["① Top-Left", "② Top-Right", "③ Bottom-Right", "④ Bottom-Left"]
    _CAL_EMOJIS = ["[1]", "[2]", "[3]", "[4]"]

    def _draw_calibration_screen(self):
        """Draw the child-friendly camera calibration screen.

        Shows camera feed with 4 pulsing corner targets for children
        to click. After all 4 are clicked, computes calibration and
        shows 'All Done!' celebration.
        """
        self._draw_background()
        t = time.time()
        W, H = Layout.WINDOW_WIDTH, Layout.WINDOW_HEIGHT

        # ── Camera feed (fill most of the screen) ──
        if self._camera_active and self._camera is not None:
            frame = self._camera.read_frame()
            if frame is not None:
                # Convert BGR → RGB and scale to screen
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                cam_surf = pygame.surfarray.make_surface(
                    np.transpose(frame_rgb, (1, 0, 2))
                )
                # Scale to fill center of screen (with margin for UI)
                cam_area = pygame.Rect(40, 100, W - 80, H - 200)
                scaled = pygame.transform.scale(
                    cam_surf, (cam_area.width, cam_area.height)
                )
                self.screen.blit(scaled, cam_area)
                # Draw border
                pygame.draw.rect(self.screen, Colors.PIP_BORDER, cam_area, 3)

                # Store camera area for click mapping
                self._cal_cam_area = cam_area
                self._cal_frame_shape = frame.shape
        else:
            # No camera — show big friendly error box
            cam_area = pygame.Rect(40, 100, W - 80, H - 200)
            pygame.draw.rect(self.screen, Colors.PIP_BG, cam_area,
                             border_radius=16)
            pygame.draw.rect(self.screen, Colors.DIFF_HARD, cam_area,
                             3, border_radius=16)

            # Big camera icon
            icon = self.font_title.render("📷", True, Colors.WHITE)
            self.screen.blit(
                icon, icon.get_rect(center=(W // 2, cam_area.centery - 80))
            )
            # Main message
            msg1 = self.font_question.render(
                "Camera Not Found!", True, Colors.DIFF_HARD
            )
            self.screen.blit(
                msg1, msg1.get_rect(center=(W // 2, cam_area.centery - 20))
            )
            # Help text
            msg2 = self.font_hud.render(
                "Please connect a camera and try again", True, Colors.HUD_TEXT
            )
            self.screen.blit(
                msg2, msg2.get_rect(center=(W // 2, cam_area.centery + 25))
            )

            # ── Retry button ──
            retry_rect = pygame.Rect(0, 0, 200, 50)
            retry_rect.center = (W // 2 - 120, cam_area.centery + 90)
            pygame.draw.rect(self.screen, Colors.PROGRESS_FILL,
                             retry_rect, border_radius=12)
            retry_t = self.font_hud.render(
                "[~] Retry", True, Colors.WHITE
            )
            self.screen.blit(
                retry_t, retry_t.get_rect(center=retry_rect.center)
            )
            self._cal_retry_rect = retry_rect

            # ── Use Mouse button ──
            mouse_rect = pygame.Rect(0, 0, 200, 50)
            mouse_rect.center = (W // 2 + 120, cam_area.centery + 90)
            pygame.draw.rect(self.screen, Colors.DIFF_MEDIUM,
                             mouse_rect, border_radius=12)
            mouse_t = self.font_hud.render(
                "[MOUSE] Use Mouse", True, Colors.WHITE
            )
            self.screen.blit(
                mouse_t, mouse_t.get_rect(center=mouse_rect.center)
            )
            self._cal_mouse_rect = mouse_rect

            self._cal_cam_area = cam_area
            self._cal_frame_shape = None
            return  # Don't draw corner targets when no camera

        # ── Title ──
        title_text = "📐 Camera Setup"
        title = self.font_title.render(title_text, True, Colors.STAR_GOLD)
        self.screen.blit(title, title.get_rect(center=(W // 2, 50)))

        # ── Show "All Done!" if calibration finished ──
        if self._cal_done and len(self._cal_points) >= 4:
            elapsed = t - self._cal_done_time
            # Green celebration overlay
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            alpha = min(180, int(elapsed * 400))
            overlay.fill((30, 200, 80, alpha))
            self.screen.blit(overlay, (0, 0))

            bounce = int(math.sin(t * 4) * 10)
            done_text = self.font_title.render(
                "[OK] All Done!", True, Colors.WHITE
            )
            self.screen.blit(
                done_text,
                done_text.get_rect(center=(W // 2, H // 2 - 40 + bounce))
            )
            hint = self.font_hud.render(
                "Starting game...", True, Colors.WHITE
            )
            self.screen.blit(
                hint, hint.get_rect(center=(W // 2, H // 2 + 40))
            )

            # Auto-transition after 2 seconds
            if elapsed > 2.0:
                self.state = GameState.READY
            return

        # ── Draw previous clicks as green markers ──
        cam_area = getattr(self, '_cal_cam_area', None)
        if cam_area:
            for i, pt in enumerate(self._cal_points):
                color = Colors.CAL_TARGETS[i]
                px, py = pt
                pygame.draw.circle(self.screen, color, (px, py), 14, 0)
                pygame.draw.circle(
                    self.screen, Colors.CAL_RING, (px, py), 16, 2
                )
                mark = self.font_small.render(
                    f"{i + 1}", True, Colors.WHITE
                )
                self.screen.blit(
                    mark, mark.get_rect(center=(px, py))
                )

        # ── Draw current target (pulsing) ──
        idx = len(self._cal_points)
        if idx < 4 and cam_area:
            # Rough corner positions on the camera area
            corners = [
                (cam_area.left + 60, cam_area.top + 60),
                (cam_area.right - 60, cam_area.top + 60),
                (cam_area.right - 60, cam_area.bottom - 60),
                (cam_area.left + 60, cam_area.bottom - 60),
            ]
            tx, ty = corners[idx]
            color = Colors.CAL_TARGETS[idx]

            # Pulsing animation
            pulse = int(math.sin(t * 5) * 8)
            r = 28 + pulse

            # Outer ring
            pygame.draw.circle(
                self.screen, Colors.CAL_RING, (tx, ty), r + 6, 3
            )
            # Filled target
            pygame.draw.circle(
                self.screen, color, (tx, ty), r, 0
            )
            # Number label
            num = self.font_question.render(
                f"{idx + 1}", True, Colors.WHITE
            )
            self.screen.blit(num, num.get_rect(center=(tx, ty)))

            # Arrow pointing to target (simple triangle)
            arrow_y = ty - r - 20
            points = [
                (tx, ty - r - 5),
                (tx - 10, arrow_y),
                (tx + 10, arrow_y),
            ]
            pygame.draw.polygon(self.screen, color, points)

        # ── Instructions ──
        if idx < 4:
            inst_text = f"Click corner {idx + 1}: {self._CAL_LABELS[idx]}"
        else:
            inst_text = "Computing..."
        inst = self.font_hud.render(inst_text, True, Colors.HIGHLIGHT)
        self.screen.blit(inst, inst.get_rect(center=(W // 2, H - 65)))

        # ── Bottom buttons ──
        # Skip button (left)
        skip_rect = pygame.Rect(50, H - 50, 140, 36)
        pygame.draw.rect(
            self.screen, Colors.DIFF_MEDIUM, skip_rect, border_radius=8
        )
        skip_t = self.font_small.render("Skip ▶", True, Colors.WHITE)
        self.screen.blit(
            skip_t, skip_t.get_rect(center=skip_rect.center)
        )
        self._cal_skip_rect = skip_rect

        # Redo button (right)
        if len(self._cal_points) > 0:
            redo_rect = pygame.Rect(W - 190, H - 50, 140, 36)
            pygame.draw.rect(
                self.screen, Colors.DIFF_HARD, redo_rect, border_radius=8
            )
            redo_t = self.font_small.render("↺ Redo", True, Colors.WHITE)
            self.screen.blit(
                redo_t, redo_t.get_rect(center=redo_rect.center)
            )
            self._cal_redo_rect = redo_rect
        else:
            self._cal_redo_rect = None

    def _handle_calibration_click(self, pos: Tuple[int, int]):
        """Handle a mouse click during calibration."""
        # Retry button (shown when camera not connected)
        retry_rect = getattr(self, '_cal_retry_rect', None)
        if retry_rect and retry_rect.collidepoint(pos):
            print("[CAL] Retrying camera connection...")
            self._init_camera_pipeline()
            if self._camera_active:
                self._cal_points = []
                print("[CAL] Camera connected! Click the 4 corners.")
            else:
                print("[CAL] Still no camera. Please connect one.")
            return

        # Use Mouse button (shown when camera not connected)
        mouse_rect = getattr(self, '_cal_mouse_rect', None)
        if mouse_rect and mouse_rect.collidepoint(pos):
            print("[CAL] Switching to mouse input.")
            self.input_mode = "mouse"
            self._cleanup_camera()
            self.state = GameState.READY
            return

        # Skip button
        skip_rect = getattr(self, '_cal_skip_rect', None)
        if skip_rect and skip_rect.collidepoint(pos):
            print("[CAL] Skipped calibration — using proportional mapping.")
            self._cal_done = True
            self._calibrator = None  # Use fallback mapping
            self.state = GameState.READY
            return

        # Redo button
        redo_rect = getattr(self, '_cal_redo_rect', None)
        if redo_rect and redo_rect.collidepoint(pos):
            self._cal_points = []
            print("[CAL] Reset calibration points.")
            return

        # Already done
        if self._cal_done or len(self._cal_points) >= 4:
            return

        # Add click as a calibration point
        cam_area = getattr(self, '_cal_cam_area', None)
        frame_shape = getattr(self, '_cal_frame_shape', None)
        if cam_area is None or frame_shape is None:
            return

        # Only accept clicks within the camera area
        if not cam_area.collidepoint(pos):
            return

        self._cal_points.append(pos)
        print(f"[CAL] Point {len(self._cal_points)}/4: {pos}")

        # If all 4 points collected, compute homography
        if len(self._cal_points) >= 4:
            self._compute_calibration(cam_area, frame_shape)

    def _compute_calibration(self, cam_area: pygame.Rect,
                             frame_shape: tuple):
        """Compute homography from the 4 clicked screen positions."""
        # Convert screen clicks to camera pixel coordinates
        cam_h, cam_w = frame_shape[:2]
        camera_pts = []
        for px, py in self._cal_points:
            # Screen position → camera pixel
            cx = (px - cam_area.left) / cam_area.width * cam_w
            cy = (py - cam_area.top) / cam_area.height * cam_h
            camera_pts.append((cx, cy))

        # Projection corners = the Pygame grid area
        proj_pts = [
            (float(Layout.GRID_LEFT), float(Layout.GRID_TOP)),
            (float(Layout.GRID_RIGHT), float(Layout.GRID_TOP)),
            (float(Layout.GRID_RIGHT), float(Layout.GRID_BOTTOM)),
            (float(Layout.GRID_LEFT), float(Layout.GRID_BOTTOM)),
        ]

        # Create calibrator and compute
        if self._calibrator is None:
            self._calibrator = CalibrationManager()

        success = self._calibrator.set_manual_points(camera_pts, proj_pts)
        if success:
            self._calibrator.save()
            error = self._calibrator.get_reprojection_error()
            print(f"[CAL] [OK] Calibration saved! Error: {error:.2f}px")
            self._cal_done = True
            self._cal_done_time = time.time()
        else:
            print("[CAL] [FAIL] Calibration failed. Please try again.")
            self._cal_points = []

    def _handle_calibration_key(self, key):
        """Handle keyboard input during calibration."""
        if key == pygame.K_ESCAPE:
            # Go back to menu
            self._cleanup_camera()
            self.state = GameState.MENU
        elif key == pygame.K_r:
            # Reset calibration points
            self._cal_points = []
            print("[CAL] Reset calibration points.")
        elif key == pygame.K_s or key == pygame.K_SPACE:
            # Skip calibration
            print("[CAL] Skipped — using proportional mapping.")
            self._cal_done = True
            self._calibrator = None
            self.state = GameState.READY

    # ────────────────── SCREEN: READY ──────────────────

    def _draw_ready_screen(self):
        """Draw the 'Get Ready' splash screen."""
        self._draw_background()

        t = time.time()

        # Title with bounce
        bounce_y = int(math.sin(t * Anim.BOUNCE_SPEED) * Anim.BOUNCE_AMPLITUDE)
        title = self.font_title.render("Smart Learning", True, Colors.STAR_GOLD)
        title_rect = title.get_rect(
            center=(Layout.WINDOW_WIDTH // 2, Layout.READY_TITLE_Y + bounce_y)
        )
        self.screen.blit(title, title_rect)

        # Subtitle
        subtitle = self.font_question.render("Educational Game System", True, Colors.WHITE)
        sub_rect = subtitle.get_rect(
            center=(Layout.WINDOW_WIDTH // 2, Layout.READY_TITLE_Y + 60)
        )
        self.screen.blit(subtitle, sub_rect)

        # Category & difficulty
        info = self.font_hud.render(
            f"Category: {self.category.title()}  |  Difficulty: {self.difficulty.title()}",
            True, Colors.HUD_TEXT
        )
        info_rect = info.get_rect(center=(Layout.WINDOW_WIDTH // 2, Layout.READY_SUBTITLE_Y))
        self.screen.blit(info, info_rect)

        # Player name
        if self.player_name:
            pname = self.font_hud.render(
                f"Player: {self.player_name}", True, Colors.PROGRESS_FILL
            )
            pname_rect = pname.get_rect(center=(Layout.WINDOW_WIDTH // 2, Layout.READY_SUBTITLE_Y - 40))
            self.screen.blit(pname, pname_rect)

        # Questions count
        q_count = self.question_engine.get_total()
        count_text = self.font_hud.render(
            f"{q_count} Questions", True, Colors.PROGRESS_FILL
        )
        count_rect = count_text.get_rect(
            center=(Layout.WINDOW_WIDTH // 2, Layout.READY_SUBTITLE_Y + 40)
        )
        self.screen.blit(count_text, count_rect)

        # Pulsing "Press SPACE" hint
        alpha = int(128 + 127 * math.sin(t * 3))
        hint = self.font_hint.render(
            "Press SPACE to Start", True, Colors.HIGHLIGHT
        )
        hint_surf = pygame.Surface(hint.get_size(), pygame.SRCALPHA)
        hint_surf.fill((255, 255, 255, alpha))
        hint_copy = hint.copy()
        hint_copy.blit(hint_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        hint_rect = hint_copy.get_rect(center=(Layout.WINDOW_WIDTH // 2, Layout.READY_HINT_Y))
        self.screen.blit(hint_copy, hint_rect)

        # Controls
        controls = [
            "SPACE = Start  |  P = Pause  |  R = Restart  |  M = Mute  |  Q = Quit"
        ]
        for i, line in enumerate(controls):
            ctrl_text = self.font_small.render(line, True, Colors.GRAY)
            ctrl_rect = ctrl_text.get_rect(
                center=(Layout.WINDOW_WIDTH // 2, Layout.READY_HINT_Y + 50 + i * 25)
            )
            self.screen.blit(ctrl_text, ctrl_rect)

    # ────────────────── SCREEN: PLAYING / FEEDBACK ──────────────────

    def _draw_game_screen(self):
        """Draw the main game screen (question + options + HUD)."""
        self._draw_background()
        self._draw_hud()
        self._draw_question_bar()
        self._draw_cells()
        self._draw_progress_bar()
        self._draw_floating_texts()

    # ────────────────── SCREEN: PAUSED ──────────────────

    def _draw_pause_overlay(self):
        """Draw semi-transparent pause overlay."""
        overlay = pygame.Surface(
            (Layout.WINDOW_WIDTH, Layout.WINDOW_HEIGHT), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        title = self.font_title.render("PAUSED", True, Colors.WHITE)
        title_rect = title.get_rect(
            center=(Layout.WINDOW_WIDTH // 2, Layout.WINDOW_HEIGHT // 2 - 30)
        )
        self.screen.blit(title, title_rect)

        hint = self.font_hint.render("Press P to Resume", True, Colors.HIGHLIGHT)
        hint_rect = hint.get_rect(
            center=(Layout.WINDOW_WIDTH // 2, Layout.WINDOW_HEIGHT // 2 + 30)
        )
        self.screen.blit(hint, hint_rect)

    # ────────────────── SCREEN: GAME OVER ──────────────────

    def _draw_game_over(self):
        """Draw the Game Over screen with stats and star rating."""
        self._draw_background()

        stats = self.score_manager.get_stats()
        accuracy = stats.get("accuracy", 0)

        # Star rating
        if accuracy >= 80:
            stars = 3
        elif accuracy >= 50:
            stars = 2
        else:
            stars = 1

        # Title
        title = self.font_gameover_title.render("Game Over!", True, Colors.STAR_GOLD)
        title_rect = title.get_rect(
            center=(Layout.WINDOW_WIDTH // 2, Layout.GAMEOVER_TITLE_Y)
        )
        self.screen.blit(title, title_rect)

        # Stars
        star_y = Layout.GAMEOVER_STARS_Y
        star_spacing = 70
        start_x = Layout.WINDOW_WIDTH // 2 - star_spacing
        for i in range(3):
            color = Colors.STAR_GOLD if i < stars else Colors.STAR_EMPTY
            star_text = self.font_star.render("*", True, color)
            star_rect = star_text.get_rect(
                center=(start_x + i * star_spacing, star_y)
            )
            self.screen.blit(star_text, star_rect)

        # Rating label
        rating_labels = {3: "Excellent!", 2: "Good Job!", 1: "Keep Trying!"}
        rating = self.font_question.render(
            rating_labels[stars], True, Colors.WHITE
        )
        r_rect = rating.get_rect(center=(Layout.WINDOW_WIDTH // 2, star_y + 50))
        self.screen.blit(rating, r_rect)

        # Stats
        stat_lines = [
            f"Score: {stats['score']}",
            f"Correct: {stats['correct']} / {stats['total']}",
            f"Accuracy: {stats['accuracy']}%",
            f"Best Streak: {stats['max_streak']}",
            f"Avg Answer Time: {stats['avg_answer_time']}s",
            f"Session Duration: {stats['session_duration']}s",
        ]

        stat_y = Layout.GAMEOVER_STATS_Y + 20
        for i, line in enumerate(stat_lines):
            color = Colors.STAR_GOLD if "Score" in line else Colors.HUD_TEXT
            text = self.font_gameover_stat.render(line, True, color)
            text_rect = text.get_rect(
                center=(Layout.WINDOW_WIDTH // 2, stat_y + i * 38)
            )
            self.screen.blit(text, text_rect)

        # Bottom hints
        hints = [
            "Press R to Play Again  |  Q to Quit"
        ]
        for i, h in enumerate(hints):
            ht = self.font_hint.render(h, True, Colors.GRAY)
            hr = ht.get_rect(
                center=(Layout.WINDOW_WIDTH // 2, Layout.WINDOW_HEIGHT - 60 + i * 25)
            )
            self.screen.blit(ht, hr)

    # ────────────────── HELPERS ──────────────────

    def _pulse_color(self, base: tuple, bright: tuple) -> tuple:
        """Return a color that pulses between base and bright."""
        t = time.time()
        factor = 0.5 + 0.5 * math.sin(t * Anim.FEEDBACK_FLASH_SPEED * math.pi)
        return tuple(
            int(base[i] + (bright[i] - base[i]) * factor) for i in range(3)
        )

    def _get_cell_at_pos(self, pos: Tuple[int, int]) -> int:
        """Return the cell index at mouse position, or -1."""
        for idx, rect in enumerate(self.cells):
            if rect.collidepoint(pos):
                return idx
        return -1

    def _find_correct_cell(self) -> int:
        """Find which cell contains the correct answer."""
        if not self.current_question:
            return -1
        correct_opt = self.current_question.get("correct_option", -1)
        for cell_idx, opt_idx in self.cell_mapping.items():
            if opt_idx == correct_opt:
                return cell_idx
        return -1

    # ────────────────── EVENT HANDLING ──────────────────

    def _handle_events(self):
        """Process all Pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    self._handle_menu_key(event.key, event.unicode)
                elif self.state == GameState.CALIBRATION:
                    self._handle_calibration_key(event.key)
                else:
                    self._handle_key(event.key)

            if event.type == pygame.MOUSEMOTION:
                if self.state == GameState.MENU:
                    self._handle_menu_hover(event.pos)
                elif self.state == GameState.PLAYING:
                    self.hovered_cell = self._get_cell_at_pos(event.pos)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == GameState.MENU:
                    self._handle_menu_click(event.pos)
                elif self.state == GameState.CALIBRATION:
                    self._handle_calibration_click(event.pos)
                elif self.state == GameState.PLAYING:
                    cell = self._get_cell_at_pos(event.pos)
                    if cell >= 0 and cell in self.cell_mapping:
                        self._answer_selected(cell, event.pos)

    def _handle_key(self, key):
        """Handle keyboard shortcuts."""
        if key == pygame.K_q or key == pygame.K_ESCAPE:
            self.running = False

        elif key == pygame.K_SPACE:
            if self.state == GameState.READY:
                self.state = GameState.PLAYING
                self.audio_manager.play_game_start()
                self._load_next_question()

        elif key == pygame.K_p:
            if self.state == GameState.PLAYING:
                self.state = GameState.PAUSED
            elif self.state == GameState.PAUSED:
                self.state = GameState.PLAYING

        elif key == pygame.K_r:
            self._restart_game()

        elif key == pygame.K_m:
            self.audio_manager.toggle_mute()

    def _answer_selected(self, cell_idx: int, click_pos: Tuple[int, int] = None):
        """Process a selected answer cell with precision scoring."""
        opt_idx = self.cell_mapping.get(cell_idx, -1)
        if opt_idx < 0:
            return

        self.selected_cell = cell_idx
        self.correct_cell = self._find_correct_cell()
        if click_pos:
            self.last_click_pos = click_pos

        # Calculate precision based on distance from cell center
        self.precision = self._calc_precision(cell_idx, click_pos)

        answer_time = time.time() - self.question_start_time
        is_correct = self.question_engine.check_answer(opt_idx)
        self.feedback_correct = is_correct

        if is_correct:
            raw_points = self.score_manager.add_correct(
                answer_time=answer_time,
                question_id=self.current_question.get("id", "")
            )
            # Apply precision multiplier (50% to 100%)
            self.points_earned = max(1, int(raw_points * self.precision))
            # Adjust score to reflect precision
            adjustment = raw_points - self.points_earned
            if adjustment > 0:
                self.score_manager._score -= adjustment

            self.audio_manager.play_correct()
            # Add floating points text with precision info
            cell_rect = self.cells[cell_idx]
            pct = int(self.precision * 100)
            self.floating_texts.append(FloatingText(
                f"+{self.points_earned}  ({pct}%)",
                cell_rect.centerx, cell_rect.top - 10,
                Colors.POINTS_FLOAT, self.font_points
            ))
        else:
            self.score_manager.add_incorrect(
                answer_time=answer_time,
                question_id=self.current_question.get("id", "")
            )
            self.audio_manager.play_incorrect()

        self.feedback_start = time.time()
        self.state = GameState.FEEDBACK

    def _calc_precision(self, cell_idx: int, click_pos: Tuple[int, int] = None) -> float:
        """Calculate hit precision: 1.0 (center) to 0.5 (edge).

        Linear interpolation based on distance from cell center.
        """
        if click_pos is None or cell_idx >= len(self.cells):
            return 1.0

        rect = self.cells[cell_idx]
        cx, cy = rect.centerx, rect.centery
        max_dist = math.sqrt((rect.width / 2) ** 2 + (rect.height / 2) ** 2)

        dx = click_pos[0] - cx
        dy = click_pos[1] - cy
        dist = math.sqrt(dx * dx + dy * dy)

        # Normalize: 0 at center, 1 at corner
        norm_dist = min(dist / max_dist, 1.0)

        # Map to 1.0 (center) → 0.5 (edge)
        precision = 1.0 - 0.5 * norm_dist
        return round(precision, 2)

    def _restart_game(self):
        """Restart the game from scratch."""
        self.question_engine.reset()
        self.question_engine.load_questions(self.category, self.difficulty)
        if self.question_engine.get_total() > self.num_questions:
            self.question_engine._questions = (
                self.question_engine._questions[:self.num_questions]
            )
        self.score_manager.reset()
        self.floating_texts.clear()
        self.state = GameState.MENU

    # ────────────────── UPDATE ──────────────────

    def _update(self):
        """Update game state each frame."""
        # Process camera input if ball mode
        if (self.state == GameState.PLAYING and
                self.input_mode == "ball" and self._camera_active):
            self._process_camera_frame()

        if self.state == GameState.FEEDBACK:
            elapsed = time.time() - self.feedback_start
            if elapsed >= Anim.FEEDBACK_DURATION:
                # Move to next question
                self.state = GameState.PLAYING
                self._load_next_question()

    # ────────────────── MAIN LOOP ──────────────────

    def run(self):
        """Run the Pygame game loop."""
        self._init_pygame()

        print("[INFO] Game window opened.  Press SPACE to start!")
        print("[INFO] Controls: SPACE=Start, P=Pause, R=Restart, M=Mute, Q=Quit")

        while self.running:
            self.clock.tick(Layout.FPS)
            self._handle_events()
            self._update()

            # Draw current state
            if self.state == GameState.MENU:
                self._draw_menu_screen()
            elif self.state == GameState.CALIBRATION:
                self._draw_calibration_screen()
            elif self.state == GameState.READY:
                self._draw_ready_screen()
            elif self.state in (GameState.PLAYING, GameState.FEEDBACK):
                self._draw_game_screen()
            elif self.state == GameState.PAUSED:
                self._draw_game_screen()
                self._draw_pause_overlay()
            elif self.state == GameState.ENDED:
                self._draw_game_over()

            # Draw PiP camera overlay before flip
            if (self.state in (GameState.PLAYING, GameState.FEEDBACK) and
                    self._camera_active):
                self._draw_camera_pip()

            pygame.display.flip()

        # Cleanup
        self._cleanup_camera()
        self.score_manager.save_session()
        pygame.quit()
        print("[INFO] Game session saved. Goodbye!")


# ─────────────────────────────────────────────────────────────
# STANDALONE RUN
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Pygame Educational Game")
    parser.add_argument("--category", default="all",
                        choices=["colors", "animals", "fruits", "vegetables", "all"])
    parser.add_argument("--difficulty", default="medium",
                        choices=["easy", "medium", "hard"])
    parser.add_argument("--questions", type=int, default=10)
    parser.add_argument("--no-audio", action="store_true")
    args = parser.parse_args()

    game = PygameGameWindow(
        category=args.category,
        difficulty=args.difficulty,
        num_questions=args.questions,
        audio_enabled=not args.no_audio,
    )
    game.run()
