"""
Smart Learning System — Main Launcher
========================================
Entry point for the educational game system.

Screen 1: Child selection (list profiles + add new)
Screen 2: Module selection (6 module buttons)
Each button opens a module → when it closes, session is logged.

Usage:
    python main.py
"""

import os
import sys
import time
import math
import random
import threading
import pygame
import numpy as np
from typing import Optional, Tuple, List

# Try to import OpenCV for camera check
try:
    import cv2
    _CV2_AVAILABLE = True
except ImportError:
    _CV2_AVAILABLE = False

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from core.child_profile import ChildProfileManager, ChildProfile, AVATAR_COLOURS
from core.session_logger import SessionLogger


# ═══════════════════════════════════════════════════════════════
# DESIGN TOKENS
# ═══════════════════════════════════════════════════════════════

class Theme:
    """Unified design tokens for the launcher UI."""

    # Window
    WIDTH = 1280
    HEIGHT = 800
    FPS = 60
    TITLE = "[*] Smart Learning System"

    # Colour palette — warm, child-friendly
    BG_GRADIENT_TOP = (25, 25, 50)
    BG_GRADIENT_MID = (35, 40, 75)
    BG_GRADIENT_BOT = (50, 55, 95)

    # Accent colours
    PRIMARY = (100, 200, 255)       # Sky blue
    SECONDARY = (255, 180, 100)     # Warm orange
    SUCCESS = (100, 220, 150)       # Mint green
    DANGER = (255, 100, 120)        # Coral red
    PURPLE = (180, 130, 255)        # Soft purple

    # Text
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 190, 220)
    TEXT_MUTED = (120, 130, 160)

    # Cards & Buttons
    CARD_BG = (55, 60, 100)
    CARD_HOVER = (70, 78, 125)
    CARD_BORDER = (90, 100, 150)
    CARD_RADIUS = 16

    # Input
    INPUT_BG = (45, 50, 85)
    INPUT_BORDER = (80, 90, 140)
    INPUT_ACTIVE = (100, 180, 255)
    INPUT_TEXT = (255, 255, 255)
    INPUT_PLACEHOLDER = (100, 110, 150)

    # Module button colours
    MODULE_COLOURS = {
        "ball_tracking":    (0, 210, 210),    # Teal
        "shape_matching":   (255, 120, 100),  # Coral
        "empathy_training": (255, 180, 80),   # Amber
        "memory_game":      (100, 210, 160),  # Mint
        "reading":          (100, 180, 255),   # Sky
        "grab_sort":        (180, 130, 255),  # Purple
        "whos_that":        (255, 140, 180),  # Pink
    }

    MODULE_ICONS = {
        "ball_tracking":    "[BALL]",
        "shape_matching":   "[SHAPE]",
        "empathy_training": "[EMOT]",
        "memory_game":      "[BRAIN]",
        "reading":          "[BOOK]",
        "grab_sort":        "[SORT]",
        "whos_that":        "[SEARCH]",
    }

    MODULE_LABELS = {
        "ball_tracking":    "Ball Tracking",
        "shape_matching":   "Shape Match",
        "empathy_training": "Empathy Training",
        "memory_game":      "Memory Game",
        "reading":          "Reading",
        "grab_sort":        "Grab & Sort",
        "whos_that":        "Who's That?",
    }

    MODULE_DESCRIPTIONS = {
        "ball_tracking":    "Throw balls to answer questions!",
        "shape_matching":   "Find shapes from the box!",
        "empathy_training": "Learn about emotions & feelings",
        "memory_game":      "Find matching card pairs",
        "reading":          "Words, letters & phonics",
        "grab_sort":        "Sort objects by colour & shape",
        "whos_that":        "Find objects by their features",
    }

    # Font sizes
    FONT_TITLE = 52
    FONT_SUBTITLE = 28
    FONT_BODY = 22
    FONT_SMALL = 18
    FONT_BUTTON = 24
    FONT_ICON = 48
    FONT_HUGE = 72

    # Animation
    HOVER_GROW = 4
    TRANSITION_SPEED = 8.0
    PARTICLE_COUNT = 30


# ═══════════════════════════════════════════════════════════════
# HELPER UTILITIES
# ═══════════════════════════════════════════════════════════════

def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex colour string to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def lerp_color(c1: Tuple, c2: Tuple, t: float) -> Tuple[int, ...]:
    """Linearly interpolate between two colours."""
    t = max(0.0, min(1.0, t))
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def draw_rounded_rect(surface, rect, color, radius, border=0, border_color=None):
    """Draw a rounded rectangle with optional border."""
    x, y, w, h = rect
    radius = min(radius, w // 2, h // 2)

    if border > 0 and border_color:
        # Draw border
        border_rect = (x - border, y - border, w + 2 * border, h + 2 * border)
        _draw_rounded_rect_filled(surface, border_rect, border_color, radius + border)

    _draw_rounded_rect_filled(surface, rect, color, radius)


def _draw_rounded_rect_filled(surface, rect, color, radius):
    """Internal: draw a filled rounded rectangle."""
    x, y, w, h = rect
    radius = min(radius, w // 2, h // 2)

    # Main body rectangles
    pygame.draw.rect(surface, color, (x + radius, y, w - 2 * radius, h))
    pygame.draw.rect(surface, color, (x, y + radius, w, h - 2 * radius))

    # Corners
    pygame.draw.circle(surface, color, (x + radius, y + radius), radius)
    pygame.draw.circle(surface, color, (x + w - radius, y + radius), radius)
    pygame.draw.circle(surface, color, (x + radius, y + h - radius), radius)
    pygame.draw.circle(surface, color, (x + w - radius, y + h - radius), radius)


# Gradient cache — stores pre-rendered gradient surfaces
_gradient_cache = {}

def draw_gradient_bg(surface, top_color, bot_color, mid_color=None):
    """Draw a vertical gradient background (cached for performance)."""
    h = surface.get_height()
    w = surface.get_width()
    key = (w, h, top_color, bot_color, mid_color)

    if key not in _gradient_cache:
        grad = pygame.Surface((w, h))
        for y in range(h):
            t = y / h
            if mid_color and t < 0.5:
                color = lerp_color(top_color, mid_color, t * 2)
            elif mid_color:
                color = lerp_color(mid_color, bot_color, (t - 0.5) * 2)
            else:
                color = lerp_color(top_color, bot_color, t)
            pygame.draw.line(grad, color, (0, y), (w, y))
        _gradient_cache[key] = grad

    surface.blit(_gradient_cache[key], (0, 0))


# ═══════════════════════════════════════════════════════════════
# PARTICLES — Floating background decoration
# ═══════════════════════════════════════════════════════════════

class Particle:
    """A floating decorative particle for background ambiance."""

    def __init__(self):
        self.x: float = 0.0
        self.y: float = 0.0
        self.size: float = 3.0
        self.speed: float = 0.5
        self.alpha: int = 50
        self.wobble_offset: float = 0.0
        self.wobble_speed: float = 1.0
        self.reset()

    def reset(self):
        """Randomize particle properties."""
        self.x = random.uniform(0, Theme.WIDTH)
        self.y = random.uniform(0, Theme.HEIGHT)
        self.size = random.uniform(2, 6)
        self.speed = random.uniform(0.2, 0.8)
        self.alpha = random.randint(30, 80)
        self.wobble_offset = random.uniform(0, math.pi * 2)
        self.wobble_speed = random.uniform(0.5, 1.5)

    def update(self, dt: float):
        """Move particle upward with wobble."""
        self.y -= self.speed * dt * 30
        self.x += math.sin(time.time() * self.wobble_speed + self.wobble_offset) * 0.3
        if self.y < -10:
            self.y = Theme.HEIGHT + 10
            self.x = random.uniform(0, Theme.WIDTH)

    def draw(self, surface):
        """Draw particle as a soft circle."""
        alpha = int(self.alpha * (0.5 + 0.5 * math.sin(time.time() * 2 + self.wobble_offset)))
        s = pygame.Surface((int(self.size * 4), int(self.size * 4)), pygame.SRCALPHA)
        pygame.draw.circle(s, (*Theme.PRIMARY[:3], alpha),
                           (int(self.size * 2), int(self.size * 2)), int(self.size))
        surface.blit(s, (int(self.x - self.size * 2), int(self.y - self.size * 2)))


# ═══════════════════════════════════════════════════════════════
# MAIN LAUNCHER APPLICATION
# ═══════════════════════════════════════════════════════════════

class Launcher:
    """Main launcher application with child selection and module selection screens."""

    # App states
    STATE_CAMERA_CHECK = "camera_check"
    STATE_CHILD_SELECT = "child_select"
    STATE_ADD_CHILD = "add_child"
    STATE_MODULE_SELECT = "module_select"
    STATE_PLAYING = "playing"

    def __init__(self):
        """Initialize Pygame and the launcher."""
        pygame.init()
        pygame.mixer.init()

        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(Theme.TITLE)
        self.clock = pygame.time.Clock()

        # Font initialization
        self._init_fonts()

        # Core systems
        self.profile_manager = ChildProfileManager()
        self.session_logger = SessionLogger()

        # State — skip camera check, start directly at child selection
        self.state = self.STATE_CHILD_SELECT
        self.selected_child: Optional[ChildProfile] = None
        self.running = True
        self.hover_index = -1
        self._transitioning = False  # guard against re-entrant state transitions

        # Add child form
        self.input_name = ""
        self.input_age = ""
        self.input_active_field = "name"  # "name" or "age"
        self.selected_colour_index = 0
        self.add_child_error = ""

        # Particles
        self.particles = [Particle() for _ in range(Theme.PARTICLE_COUNT)]

        # Animation state
        self.screen_alpha = 0.0
        self.time_offset = time.time()

        # Module order for grid layout
        self.module_order = [
            "ball_tracking",
            "shape_matching",
            "empathy_training",
            "memory_game",
            "reading",
            "grab_sort",
            "whos_that",
        ]

        # ── Camera check state (disabled - skipping camera check) ──
        # Camera check is now disabled to go straight to child selection
        self._cam_check_status = "skipped"
        self._cam_check_message = "Camera check disabled"
        self._cam_check_cap = None          # cv2.VideoCapture
        self._cam_check_frame = None        # latest numpy frame
        self._cam_check_surface = None      # pygame surface of camera feed
        self._cam_check_thread = None
        self._cam_check_start_time = time.time()
        self._cam_check_btn_continue = pygame.Rect(0, 0, 0, 0)
        self._cam_check_btn_skip = pygame.Rect(0, 0, 0, 0)
        self._cam_check_btn_retry = pygame.Rect(0, 0, 0, 0)
        self._cam_check_hover = ""  # which button is hovered
        self._cam_check_resolution = ""
        self._cam_check_fps = 0.0
        self._cam_check_frame_count = 0
        # Camera detection disabled - skip to child selection

    def _init_fonts(self):
        """Initialize fonts with fallback support."""
        families = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]
        self.font_family = None

        for family in families:
            try:
                test = pygame.font.SysFont(family, 20)
                if test:
                    self.font_family = family
                    break
            except Exception:
                continue

        if not self.font_family:
            self.font_family = None  # Use default

        self.font_title = pygame.font.SysFont(self.font_family, Theme.FONT_TITLE, bold=True)
        self.font_subtitle = pygame.font.SysFont(self.font_family, Theme.FONT_SUBTITLE)
        self.font_body = pygame.font.SysFont(self.font_family, Theme.FONT_BODY)
        self.font_small = pygame.font.SysFont(self.font_family, Theme.FONT_SMALL)
        self.font_button = pygame.font.SysFont(self.font_family, Theme.FONT_BUTTON, bold=True)
        self.font_icon = pygame.font.SysFont(self.font_family, Theme.FONT_ICON)
        self.font_huge = pygame.font.SysFont(self.font_family, Theme.FONT_HUGE, bold=True)

    def _reinit_display(self):
        """Fully re-initialize the Pygame display and fonts after a module exits.
        
        Modules call pygame.quit() which destroys the display, fonts, and mixer.
        This method rebuilds everything so the launcher can resume.
        """
        # Clear stale gradient cache containing invalidated Surface objects
        global _gradient_cache
        _gradient_cache.clear()

        if not pygame.get_init():
            pygame.init()
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except Exception:
                pass

        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption(Theme.TITLE)
        self._init_fonts()
        self.screen_alpha = 0.0
        self.particles = [Particle() for _ in range(Theme.PARTICLE_COUNT)]

    # ─── MAIN LOOP ────────────────────────────────────────────

    def run(self):
        """Main application loop."""
        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0

            # Smooth screen transition
            self.screen_alpha = min(1.0, self.screen_alpha + dt * Theme.TRANSITION_SPEED)

            # Event handling
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                self._handle_event(event)

            # Update
            for p in self.particles:
                p.update(dt)

            # Draw
            self._draw()
            pygame.display.flip()

        pygame.quit()

    def _handle_event(self, event):
        """Route events to the current state handler."""
        if self.state == self.STATE_CAMERA_CHECK:
            self._handle_camera_check_event(event)
        elif self.state == self.STATE_CHILD_SELECT:
            self._handle_child_select_event(event)
        elif self.state == self.STATE_ADD_CHILD:
            self._handle_add_child_event(event)
        elif self.state == self.STATE_MODULE_SELECT:
            self._handle_module_select_event(event)

    def _draw(self):
        """Route drawing to the current state renderer."""
        # Background gradient
        draw_gradient_bg(self.screen, Theme.BG_GRADIENT_TOP, Theme.BG_GRADIENT_BOT, Theme.BG_GRADIENT_MID)

        # Particles
        for p in self.particles:
            p.draw(self.screen)

        # State-specific rendering
        if self.state == self.STATE_CAMERA_CHECK:
            self._draw_camera_check()
        elif self.state == self.STATE_CHILD_SELECT:
            self._draw_child_select()
        elif self.state == self.STATE_ADD_CHILD:
            self._draw_add_child()
        elif self.state == self.STATE_MODULE_SELECT:
            self._draw_module_select()

    # ─── STATE: CAMERA CHECK ──────────────────────────────────

    def _start_camera_detection(self):
        """Start camera detection in a background thread to avoid blocking the UI."""
        self._cam_check_status = "detecting"
        self._cam_check_message = "Detecting webcam..."
        self._cam_check_start_time = time.time()
        self._cam_check_frame = None
        self._cam_check_surface = None
        self._cam_check_frame_count = 0

        if not _CV2_AVAILABLE:
            self._cam_check_status = "failed"
            self._cam_check_message = "OpenCV not installed — camera unavailable"
            return

        def _try_open_with_timeout(cam_idx, backend_id, timeout=3.0):
            """Try to open a camera with a timeout to prevent hangs."""
            result = [None]
            def _open():
                try:
                    result[0] = cv2.VideoCapture(cam_idx, backend_id)
                except Exception:
                    result[0] = None
            t = threading.Thread(target=_open, daemon=True)
            t.start()
            t.join(timeout=timeout)
            if t.is_alive():
                return None  # Timed out - camera open is hanging
            cap = result[0]
            if cap is not None and cap.isOpened():
                return cap
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
            return None

        def _detect():
            try:
                # Define backends to try (with timeouts so nothing hangs)
                if sys.platform == 'win32':
                    attempts = [
                        (0, cv2.CAP_DSHOW, "DSHOW idx=0"),
                        (0, cv2.CAP_MSMF,  "MSMF idx=0"),
                        (1, cv2.CAP_DSHOW, "DSHOW idx=1"),
                        (1, cv2.CAP_MSMF,  "MSMF idx=1"),
                        (0, cv2.CAP_ANY,   "ANY idx=0"),
                    ]
                else:
                    attempts = [
                        (0, cv2.CAP_ANY, "ANY idx=0"),
                        (1, cv2.CAP_ANY, "ANY idx=1"),
                    ]

                cap = None
                for cam_idx, backend, label in attempts:
                    print(f"[CameraCheck] Trying {label}...")
                    cap = _try_open_with_timeout(cam_idx, backend, timeout=3.0)
                    if cap is not None:
                        # Verify we can actually read a frame
                        ret, test_frame = cap.read()
                        if ret and test_frame is not None and test_frame.size > 0:
                            print(f"[CameraCheck] SUCCESS with {label}")
                            break
                        else:
                            print(f"[CameraCheck] {label} opened but can't read frames")
                            try:
                                cap.release()
                            except Exception:
                                pass
                            cap = None
                    else:
                        print(f"[CameraCheck] {label} failed")

                if cap is None:
                    self._cam_check_status = "failed"
                    self._cam_check_message = "No webcam detected -- check connection"
                    return

                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_FPS, 30)

                # Warmup: read a few frames
                ok_frame = None
                for _ in range(10):
                    ret, frame = cap.read()
                    if ret and frame is not None and frame.size > 0:
                        ok_frame = frame
                        break
                    time.sleep(0.05)

                if ok_frame is None:
                    cap.release()
                    self._cam_check_status = "failed"
                    self._cam_check_message = "Webcam opened but no frames received"
                    return

                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                self._cam_check_resolution = f"{w} x {h}"
                self._cam_check_cap = cap
                self._cam_check_status = "connected"
                self._cam_check_message = "Webcam connected successfully!"
                print(f"[CameraCheck] Camera ready: {w}x{h}")

            except Exception as e:
                self._cam_check_status = "failed"
                self._cam_check_message = f"Camera error: {str(e)[:60]}"
                print(f"[CameraCheck] Error: {e}")

        self._cam_check_thread = threading.Thread(target=_detect, daemon=True)
        self._cam_check_thread.start()

    def _release_camera_check(self):
        """Release the camera used during the check screen."""
        if self._cam_check_cap is not None:
            try:
                self._cam_check_cap.release()
            except Exception:
                pass
            self._cam_check_cap = None
        self._cam_check_frame = None
        self._cam_check_surface = None

    def _transition_to_home(self):
        """Clean up camera check and go to child selection."""
        if self._transitioning:
            return
        self._transitioning = True
        self._release_camera_check()
        self.state = self.STATE_CHILD_SELECT
        self.screen_alpha = 0.0
        # Flush all queued events so accumulated clicks don't bleed into next screen
        pygame.event.clear()
        self._transitioning = False

    def _handle_camera_check_event(self, event):
        """Handle events on the camera check screen."""
        status = self._cam_check_status

        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            self._cam_check_hover = ""
            # Only test buttons that are visible for the current status
            if status == "connected" and self._cam_check_btn_continue.width > 0:
                if self._cam_check_btn_continue.collidepoint(mx, my):
                    self._cam_check_hover = "continue"
                    return
            if status in ("failed", "detecting") and self._cam_check_btn_skip.width > 0:
                if self._cam_check_btn_skip.collidepoint(mx, my):
                    self._cam_check_hover = "skip"
                    return
            if status == "failed" and self._cam_check_btn_retry.width > 0:
                if self._cam_check_btn_retry.collidepoint(mx, my):
                    self._cam_check_hover = "retry"

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if status == "connected":
                if self._cam_check_btn_continue.width > 0 and self._cam_check_btn_continue.collidepoint(mx, my):
                    self._transition_to_home()
                    return
            if status in ("connected", "failed", "detecting"):
                if self._cam_check_btn_skip.width > 0 and self._cam_check_btn_skip.collidepoint(mx, my):
                    self._transition_to_home()
                    return
            if status == "failed":
                if self._cam_check_btn_retry.width > 0 and self._cam_check_btn_retry.collidepoint(mx, my):
                    self._release_camera_check()
                    self._start_camera_detection()
                    return

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and status in ("connected", "failed"):
                self._transition_to_home()
            elif event.key == pygame.K_ESCAPE:
                self._transition_to_home()

    def _draw_camera_check(self):
        """Draw the webcam validation screen."""
        W, H = self.screen.get_size()
        cx = W // 2
        t = time.time()

        # ── Title ──
        bounce = int(math.sin(t * 2) * 4)
        title = self.font_title.render("Webcam Setup", True, Theme.PRIMARY)
        title_rect = title.get_rect(center=(cx, 55 + bounce))
        self.screen.blit(title, title_rect)

        subtitle = self.font_small.render(
            "Checking camera connection before we begin", True, Theme.TEXT_SECONDARY
        )
        self.screen.blit(subtitle, subtitle.get_rect(center=(cx, 95)))

        # ── Camera Preview Area ──
        preview_w, preview_h = 560, 420
        preview_x = cx - preview_w // 2
        preview_y = 125
        preview_rect = pygame.Rect(preview_x, preview_y, preview_w, preview_h)

        # Background panel with border
        panel_pad = 6
        panel_rect = preview_rect.inflate(panel_pad * 2, panel_pad * 2)
        pygame.draw.rect(self.screen, (20, 22, 40), panel_rect, border_radius=16)

        if self._cam_check_status == "connected" and self._cam_check_cap is not None:
            # Read a fresh frame
            ret, frame = self._cam_check_cap.read()
            if ret and frame is not None:
                self._cam_check_frame_count += 1
                # Mirror the frame horizontally for natural feel
                frame = cv2.flip(frame, 1)
                # Convert BGR -> RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # Resize to preview size
                frame_rgb = cv2.resize(frame_rgb, (preview_w, preview_h))
                # Convert to pygame surface
                try:
                    frame_transposed = np.ascontiguousarray(
                        np.transpose(frame_rgb, (1, 0, 2))
                    )
                    self._cam_check_surface = pygame.surfarray.make_surface(frame_transposed)
                except Exception:
                    # Fallback: use frombuffer (slower but more compatible)
                    self._cam_check_surface = pygame.image.frombuffer(
                        frame_rgb.tobytes(), (preview_w, preview_h), "RGB"
                    )

            if self._cam_check_surface:
                self.screen.blit(self._cam_check_surface, (preview_x, preview_y))

                # Green border for connected
                pygame.draw.rect(self.screen, Theme.SUCCESS, preview_rect, 3, border_radius=4)

                # Overlay: "LIVE" badge
                live_bg = pygame.Rect(preview_x + 10, preview_y + 10, 60, 26)
                pygame.draw.rect(self.screen, (220, 50, 50), live_bg, border_radius=6)
                live_txt = self.font_small.render("LIVE", True, (255, 255, 255))
                self.screen.blit(live_txt, live_txt.get_rect(center=live_bg.center))

                # FPS counter
                fps_txt = self.font_small.render(
                    f"{self._cam_check_resolution}", True, (200, 200, 200)
                )
                self.screen.blit(fps_txt, (preview_x + preview_w - fps_txt.get_width() - 10, preview_y + 12))
            else:
                # Surface not ready yet
                pygame.draw.rect(self.screen, (40, 44, 70), preview_rect, border_radius=4)
                wait_txt = self.font_body.render("Loading preview...", True, Theme.TEXT_MUTED)
                self.screen.blit(wait_txt, wait_txt.get_rect(center=preview_rect.center))

        elif self._cam_check_status == "detecting":
            # Animated detecting state
            pygame.draw.rect(self.screen, (40, 44, 70), preview_rect, border_radius=4)
            pygame.draw.rect(self.screen, Theme.CARD_BORDER, preview_rect, 2, border_radius=4)

            # Spinner animation
            spinner_cx, spinner_cy = preview_rect.centerx, preview_rect.centery - 20
            num_dots = 8
            for i in range(num_dots):
                angle = (i / num_dots) * math.pi * 2 + t * 3
                dx = int(math.cos(angle) * 30)
                dy = int(math.sin(angle) * 30)
                alpha_val = int(80 + 175 * ((i / num_dots + t * 0.5) % 1.0))
                alpha_val = min(255, alpha_val)
                dot_color = (*Theme.PRIMARY[:3],)
                dot_size = 5 if (int(t * 8) % num_dots == i) else 3
                pygame.draw.circle(
                    self.screen, dot_color,
                    (spinner_cx + dx, spinner_cy + dy), dot_size
                )

            detect_txt = self.font_body.render("Searching for webcam...", True, Theme.TEXT_SECONDARY)
            self.screen.blit(detect_txt, detect_txt.get_rect(center=(preview_rect.centerx, preview_rect.centery + 40)))

            # Elapsed time
            elapsed = time.time() - self._cam_check_start_time
            time_txt = self.font_small.render(f"Elapsed: {elapsed:.0f}s", True, Theme.TEXT_MUTED)
            self.screen.blit(time_txt, time_txt.get_rect(center=(preview_rect.centerx, preview_rect.centery + 70)))

        elif self._cam_check_status == "failed":
            # Error state
            pygame.draw.rect(self.screen, (50, 30, 35), preview_rect, border_radius=4)
            pygame.draw.rect(self.screen, Theme.DANGER, preview_rect, 2, border_radius=4)

            # X icon
            x_txt = self.font_huge.render("X", True, (255, 80, 80))
            self.screen.blit(x_txt, x_txt.get_rect(center=(preview_rect.centerx, preview_rect.centery - 30)))

            fail_txt = self.font_body.render("No Camera Detected", True, Theme.DANGER)
            self.screen.blit(fail_txt, fail_txt.get_rect(center=(preview_rect.centerx, preview_rect.centery + 30)))

            hint_txt = self.font_small.render(
                "Check USB connection and close other camera apps", True, Theme.TEXT_MUTED
            )
            self.screen.blit(hint_txt, hint_txt.get_rect(center=(preview_rect.centerx, preview_rect.centery + 60)))

        # ── Status Bar ──
        status_y = preview_y + preview_h + 20

        # Status indicator dot + text
        if self._cam_check_status == "connected":
            dot_color = Theme.SUCCESS
            status_label = self._cam_check_message
            label_color = Theme.SUCCESS
        elif self._cam_check_status == "detecting":
            # Pulsing dot
            pulse = int(127 + 128 * math.sin(t * 4))
            dot_color = (pulse, pulse, 50)
            status_label = self._cam_check_message
            label_color = Theme.TEXT_SECONDARY
        else:  # failed
            dot_color = Theme.DANGER
            status_label = self._cam_check_message
            label_color = Theme.DANGER

        pygame.draw.circle(self.screen, dot_color, (cx - 160, status_y + 10), 8)
        status_surf = self.font_body.render(status_label, True, label_color)
        self.screen.blit(status_surf, (cx - 145, status_y))

        # ── Buttons ──
        btn_y = status_y + 55
        btn_h = 50
        btn_radius = 12

        if self._cam_check_status == "connected":
            # Continue button (primary)
            btn_w = 260
            bx = cx - btn_w // 2
            self._cam_check_btn_continue = pygame.Rect(bx, btn_y, btn_w, btn_h)
            is_hover = self._cam_check_hover == "continue"
            bg = Theme.SUCCESS if not is_hover else lerp_color(Theme.SUCCESS, (255, 255, 255), 0.2)
            pygame.draw.rect(self.screen, bg, self._cam_check_btn_continue, border_radius=btn_radius)
            pygame.draw.rect(self.screen, (255, 255, 255), self._cam_check_btn_continue, 2 if not is_hover else 3, border_radius=btn_radius)
            btn_txt = self.font_button.render("Continue  >>>", True, (20, 20, 20))
            self.screen.blit(btn_txt, btn_txt.get_rect(center=self._cam_check_btn_continue.center))

        elif self._cam_check_status == "failed":
            # Retry button
            btn_w = 180
            gap = 30
            total = btn_w * 2 + gap
            bx1 = cx - total // 2
            bx2 = bx1 + btn_w + gap

            self._cam_check_btn_retry = pygame.Rect(bx1, btn_y, btn_w, btn_h)
            is_hover_r = self._cam_check_hover == "retry"
            bg_r = Theme.SECONDARY if not is_hover_r else lerp_color(Theme.SECONDARY, (255, 255, 255), 0.2)
            pygame.draw.rect(self.screen, bg_r, self._cam_check_btn_retry, border_radius=btn_radius)
            pygame.draw.rect(self.screen, (255, 255, 255), self._cam_check_btn_retry, 2, border_radius=btn_radius)
            retry_txt = self.font_button.render("Retry", True, (20, 20, 20))
            self.screen.blit(retry_txt, retry_txt.get_rect(center=self._cam_check_btn_retry.center))

            # Skip button
            self._cam_check_btn_skip = pygame.Rect(bx2, btn_y, btn_w, btn_h)
            is_hover_s = self._cam_check_hover == "skip"
            bg_s = Theme.CARD_BG if not is_hover_s else Theme.CARD_HOVER
            pygame.draw.rect(self.screen, bg_s, self._cam_check_btn_skip, border_radius=btn_radius)
            pygame.draw.rect(self.screen, Theme.CARD_BORDER, self._cam_check_btn_skip, 2, border_radius=btn_radius)
            skip_txt = self.font_button.render("Skip  >>>", True, Theme.TEXT_SECONDARY)
            self.screen.blit(skip_txt, skip_txt.get_rect(center=self._cam_check_btn_skip.center))

        elif self._cam_check_status == "detecting":
            # Skip button (bottom, less prominent)
            btn_w = 160
            bx = cx - btn_w // 2
            self._cam_check_btn_skip = pygame.Rect(bx, btn_y, btn_w, btn_h)
            is_hover_s = self._cam_check_hover == "skip"
            bg_s = Theme.CARD_BG if not is_hover_s else Theme.CARD_HOVER
            pygame.draw.rect(self.screen, bg_s, self._cam_check_btn_skip, border_radius=btn_radius)
            pygame.draw.rect(self.screen, Theme.CARD_BORDER, self._cam_check_btn_skip, 2, border_radius=btn_radius)
            skip_txt = self.font_button.render("Skip", True, Theme.TEXT_MUTED)
            self.screen.blit(skip_txt, skip_txt.get_rect(center=self._cam_check_btn_skip.center))

        # ── Footer hint ──
        hint_y = H - 35
        hint = self.font_small.render(
            "Press ENTER to continue  |  ESC to skip", True, Theme.TEXT_MUTED
        )
        self.screen.blit(hint, hint.get_rect(center=(cx, hint_y)))

    # ─── STATE: CHILD SELECTION ───────────────────────────────

    def _handle_child_select_event(self, event):
        """Handle events on the child selection screen."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            children = self.profile_manager.get_all_children()

            # Check child cards
            for i, child in enumerate(children):
                card_rect = self._get_child_card_rect(i, len(children))
                if card_rect and card_rect.collidepoint(mx, my):
                    self.selected_child = child
                    self.state = self.STATE_MODULE_SELECT
                    self.screen_alpha = 0.0
                    self.hover_index = -1
                    return

            # Check "Add New Child" button
            add_rect = self._get_add_child_button_rect(len(children))
            if add_rect and add_rect.collidepoint(mx, my):
                self.state = self.STATE_ADD_CHILD
                self.screen_alpha = 0.0
                self.input_name = ""
                self.input_age = ""
                self.input_active_field = "name"
                self.selected_colour_index = len(children) % len(AVATAR_COLOURS)
                self.add_child_error = ""
                pygame.event.clear()
                return

            # Check "Teacher Panel" button
            teacher_rect = pygame.Rect(Theme.WIDTH - 220, Theme.HEIGHT - 70, 190, 45)
            if teacher_rect.collidepoint(mx, my) and not getattr(self, '_teacher_launching', False):
                self._teacher_launching = True
                self._launch_teacher_admin()
                pygame.event.clear()
                self._teacher_launching = False
                return

        elif event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            children = self.profile_manager.get_all_children()
            self.hover_index = -1
            for i in range(len(children)):
                card_rect = self._get_child_card_rect(i, len(children))
                if card_rect and card_rect.collidepoint(mx, my):
                    self.hover_index = i
                    break
            # Check add button hover
            add_rect = self._get_add_child_button_rect(len(children))
            if add_rect and add_rect.collidepoint(mx, my):
                self.hover_index = len(children)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False

    def _get_child_card_rect(self, index: int, total: int) -> Optional[pygame.Rect]:
        """Calculate the rect for a child profile card."""
        cards_per_row = min(total, 3)
        card_w = 220
        card_h = 220
        gap = 30
        total_w = cards_per_row * card_w + (cards_per_row - 1) * gap
        start_x = (Theme.WIDTH - total_w) // 2

        row = index // 3
        col = index % 3
        x = start_x + col * (card_w + gap)
        y = 250 + row * (card_h + gap)

        return pygame.Rect(x, y, card_w, card_h)

    def _get_add_child_button_rect(self, num_children: int) -> pygame.Rect:
        """Get rect for the 'Add New Child' button."""
        btn_w = 280
        btn_h = 55
        x = (Theme.WIDTH - btn_w) // 2
        rows = (num_children // 3) + 1
        y = 250 + rows * 250 + 20
        y = min(y, Theme.HEIGHT - 100)
        return pygame.Rect(x, y, btn_w, btn_h)

    def _draw_child_select(self):
        """Draw the child selection screen."""
        # Title with bounce animation
        bounce = math.sin(time.time() * 2) * 5
        title = self.font_title.render("Who's Playing?", True, Theme.TEXT_PRIMARY)
        title_rect = title.get_rect(centerx=Theme.WIDTH // 2, y=50 + bounce)
        self.screen.blit(title, title_rect)

        # Subtitle
        subtitle = self.font_subtitle.render("Select your profile to start learning!", True, Theme.TEXT_SECONDARY)
        sub_rect = subtitle.get_rect(centerx=Theme.WIDTH // 2, y=120)
        self.screen.blit(subtitle, sub_rect)

        # Decorative line
        line_w = 300
        pygame.draw.line(self.screen, Theme.PRIMARY,
                         (Theme.WIDTH // 2 - line_w // 2, 170),
                         (Theme.WIDTH // 2 + line_w // 2, 170), 2)

        # Child cards
        children = self.profile_manager.get_all_children()

        if not children:
            # No profiles yet message
            msg = self.font_body.render("No profiles yet! Add a child to begin.", True, Theme.TEXT_MUTED)
            msg_rect = msg.get_rect(centerx=Theme.WIDTH // 2, y=350)
            self.screen.blit(msg, msg_rect)
        else:
            for i, child in enumerate(children):
                self._draw_child_card(i, child, len(children))

        # Add New Child button
        add_rect = self._get_add_child_button_rect(len(children))
        is_hover = self.hover_index == len(children)
        btn_color = Theme.SUCCESS if not is_hover else lerp_color(Theme.SUCCESS, (180, 255, 200), 0.5)
        draw_rounded_rect(self.screen, add_rect, btn_color, 14)

        plus_text = self.font_button.render("+ Add New Child", True, Theme.TEXT_PRIMARY)
        plus_rect = plus_text.get_rect(center=add_rect.center)
        self.screen.blit(plus_text, plus_rect)

        # Teacher Panel button (bottom-right)
        teacher_rect = pygame.Rect(Theme.WIDTH - 220, Theme.HEIGHT - 70, 190, 45)
        draw_rounded_rect(self.screen, teacher_rect, (60, 65, 105), 10, 1, Theme.PURPLE)
        teacher_text = self.font_small.render("[ADMIN] Teacher Panel", True, Theme.PURPLE)
        self.screen.blit(teacher_text, teacher_text.get_rect(center=teacher_rect.center))

    def _draw_child_card(self, index: int, child: ChildProfile, total: int):
        """Draw a single child profile card."""
        rect = self._get_child_card_rect(index, total)
        if not rect:
            return

        is_hover = self.hover_index == index
        grow = Theme.HOVER_GROW if is_hover else 0
        card_rect = (rect.x - grow, rect.y - grow, rect.w + grow * 2, rect.h + grow * 2)

        # Card background with glow on hover
        bg_color = Theme.CARD_HOVER if is_hover else Theme.CARD_BG
        border_color = hex_to_rgb(child.avatar_colour) if is_hover else Theme.CARD_BORDER
        draw_rounded_rect(self.screen, card_rect, bg_color, Theme.CARD_RADIUS, 2, border_color)

        cx = rect.centerx
        cy = rect.y

        # Avatar circle
        avatar_color = hex_to_rgb(child.avatar_colour)
        avatar_y = cy + 60
        pygame.draw.circle(self.screen, avatar_color, (cx, avatar_y), 40)
        pygame.draw.circle(self.screen, lerp_color(avatar_color, (255, 255, 255), 0.3),
                           (cx, avatar_y), 40, 2)

        # Avatar initials
        initials = self.font_button.render(child.get_initials(), True, Theme.TEXT_PRIMARY)
        init_rect = initials.get_rect(center=(cx, avatar_y))
        self.screen.blit(initials, init_rect)

        # Name
        name = self.font_button.render(child.name, True, Theme.TEXT_PRIMARY)
        name_rect = name.get_rect(centerx=cx, y=avatar_y + 55)
        self.screen.blit(name, name_rect)

        # Age badge
        age_text = self.font_small.render(f"Age {child.age}", True, Theme.TEXT_SECONDARY)
        age_rect = age_text.get_rect(centerx=cx, y=avatar_y + 85)
        self.screen.blit(age_text, age_rect)

        # Sessions count
        sessions = len(child.session_ids)
        sessions_text = self.font_small.render(
            f"{sessions} session{'s' if sessions != 1 else ''}",
            True, Theme.TEXT_MUTED
        )
        sess_rect = sessions_text.get_rect(centerx=cx, y=avatar_y + 110)
        self.screen.blit(sessions_text, sess_rect)

    # ─── STATE: ADD CHILD ─────────────────────────────────────

    def _handle_add_child_event(self, event):
        """Handle events on the add child form."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = self.STATE_CHILD_SELECT
                self.screen_alpha = 0.0
                return

            if event.key == pygame.K_TAB:
                self.input_active_field = "age" if self.input_active_field == "name" else "name"
                return

            if event.key == pygame.K_RETURN:
                self._submit_add_child()
                return

            if event.key == pygame.K_BACKSPACE:
                if self.input_active_field == "name":
                    self.input_name = self.input_name[:-1]
                else:
                    self.input_age = self.input_age[:-1]
                return

            # Text input
            if event.unicode and event.unicode.isprintable():
                if self.input_active_field == "name" and len(self.input_name) < 20:
                    self.input_name += event.unicode
                elif self.input_active_field == "age" and len(self.input_age) < 2:
                    if event.unicode.isdigit():
                        self.input_age += event.unicode

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # Click on name field
            name_rect = pygame.Rect(Theme.WIDTH // 2 - 200, 260, 400, 50)
            if name_rect.collidepoint(mx, my):
                self.input_active_field = "name"

            # Click on age field
            age_rect = pygame.Rect(Theme.WIDTH // 2 - 200, 370, 400, 50)
            if age_rect.collidepoint(mx, my):
                self.input_active_field = "age"

            # Click on colour swatches
            swatch_y = 470
            swatch_size = 40
            swatch_gap = 12
            total_swatches = len(AVATAR_COLOURS)
            total_swatch_w = total_swatches * swatch_size + (total_swatches - 1) * swatch_gap
            swatch_start_x = (Theme.WIDTH - total_swatch_w) // 2

            for i in range(total_swatches):
                sx = swatch_start_x + i * (swatch_size + swatch_gap)
                swatch_rect = pygame.Rect(sx, swatch_y, swatch_size, swatch_size)
                if swatch_rect.collidepoint(mx, my):
                    self.selected_colour_index = i

            # Submit button
            submit_rect = pygame.Rect(Theme.WIDTH // 2 - 120, 560, 240, 55)
            if submit_rect.collidepoint(mx, my):
                self._submit_add_child()

            # Back button
            back_rect = pygame.Rect(Theme.WIDTH // 2 - 120, 630, 240, 45)
            if back_rect.collidepoint(mx, my):
                self.state = self.STATE_CHILD_SELECT
                self.screen_alpha = 0.0

    def _submit_add_child(self):
        """Validate and submit the add child form."""
        name = self.input_name.strip()
        age_str = self.input_age.strip()

        if not name:
            self.add_child_error = "Please enter a name!"
            return
        if not age_str:
            self.add_child_error = "Please enter an age!"
            return

        try:
            age = int(age_str)
            if not (2 <= age <= 10):
                self.add_child_error = "Age must be between 2 and 10!"
                return
        except ValueError:
            self.add_child_error = "Age must be a number!"
            return

        colour = AVATAR_COLOURS[self.selected_colour_index]
        self.profile_manager.add_child(name, age, colour)

        # Return to child selection
        self.state = self.STATE_CHILD_SELECT
        self.screen_alpha = 0.0
        self.hover_index = -1

    def _draw_add_child(self):
        """Draw the add child form."""
        # Title
        title = self.font_title.render("New Learner", True, Theme.TEXT_PRIMARY)
        title_rect = title.get_rect(centerx=Theme.WIDTH // 2, y=50)
        self.screen.blit(title, title_rect)

        # Subtitle
        sub = self.font_subtitle.render("Tell us about yourself!", True, Theme.TEXT_SECONDARY)
        sub_rect = sub.get_rect(centerx=Theme.WIDTH // 2, y=120)
        self.screen.blit(sub, sub_rect)

        # Decorative line
        line_w = 200
        pygame.draw.line(self.screen, Theme.SECONDARY,
                         (Theme.WIDTH // 2 - line_w // 2, 170),
                         (Theme.WIDTH // 2 + line_w // 2, 170), 2)

        cx = Theme.WIDTH // 2

        # Name field
        name_label = self.font_body.render("What's your name?", True, Theme.TEXT_SECONDARY)
        self.screen.blit(name_label, (cx - 200, 230))

        name_rect = pygame.Rect(cx - 200, 260, 400, 50)
        name_border = Theme.INPUT_ACTIVE if self.input_active_field == "name" else Theme.INPUT_BORDER
        draw_rounded_rect(self.screen, name_rect, Theme.INPUT_BG, 10, 2, name_border)

        if self.input_name:
            name_surf = self.font_button.render(self.input_name, True, Theme.INPUT_TEXT)
        else:
            name_surf = self.font_button.render("Type your name...", True, Theme.INPUT_PLACEHOLDER)
        self.screen.blit(name_surf, (name_rect.x + 15, name_rect.y + 12))

        # Blinking cursor
        if self.input_active_field == "name" and int(time.time() * 2) % 2 == 0:
            cursor_x = name_rect.x + 15 + self.font_button.size(self.input_name)[0]
            pygame.draw.line(self.screen, Theme.INPUT_ACTIVE,
                             (cursor_x, name_rect.y + 10), (cursor_x, name_rect.y + 40), 2)

        # Age field
        age_label = self.font_body.render("How old are you?", True, Theme.TEXT_SECONDARY)
        self.screen.blit(age_label, (cx - 200, 340))

        age_rect = pygame.Rect(cx - 200, 370, 400, 50)
        age_border = Theme.INPUT_ACTIVE if self.input_active_field == "age" else Theme.INPUT_BORDER
        draw_rounded_rect(self.screen, age_rect, Theme.INPUT_BG, 10, 2, age_border)

        if self.input_age:
            age_surf = self.font_button.render(self.input_age, True, Theme.INPUT_TEXT)
        else:
            age_surf = self.font_button.render("Age (2-10)...", True, Theme.INPUT_PLACEHOLDER)
        self.screen.blit(age_surf, (age_rect.x + 15, age_rect.y + 12))

        if self.input_active_field == "age" and int(time.time() * 2) % 2 == 0:
            cursor_x = age_rect.x + 15 + self.font_button.size(self.input_age)[0]
            pygame.draw.line(self.screen, Theme.INPUT_ACTIVE,
                             (cursor_x, age_rect.y + 10), (cursor_x, age_rect.y + 40), 2)

        # Colour picker label
        colour_label = self.font_body.render("Pick your favourite colour!", True, Theme.TEXT_SECONDARY)
        self.screen.blit(colour_label, (cx - 200, 440))

        # Colour swatches
        swatch_y = 470
        swatch_size = 40
        swatch_gap = 12
        total_swatches = len(AVATAR_COLOURS)
        total_swatch_w = total_swatches * swatch_size + (total_swatches - 1) * swatch_gap
        swatch_start_x = (Theme.WIDTH - total_swatch_w) // 2

        for i, colour in enumerate(AVATAR_COLOURS):
            sx = swatch_start_x + i * (swatch_size + swatch_gap)
            rgb = hex_to_rgb(colour)
            is_selected = i == self.selected_colour_index

            if is_selected:
                # Selected glow
                glow_surf = pygame.Surface((swatch_size + 8, swatch_size + 8), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (*rgb, 100),
                                   (swatch_size // 2 + 4, swatch_size // 2 + 4), swatch_size // 2 + 4)
                self.screen.blit(glow_surf, (sx - 4, swatch_y - 4))

            pygame.draw.circle(self.screen, rgb,
                               (sx + swatch_size // 2, swatch_y + swatch_size // 2),
                               swatch_size // 2)

            if is_selected:
                pygame.draw.circle(self.screen, Theme.TEXT_PRIMARY,
                                   (sx + swatch_size // 2, swatch_y + swatch_size // 2),
                                   swatch_size // 2, 3)
                # Checkmark
                check = self.font_small.render("[OK]", True, Theme.TEXT_PRIMARY)
                check_rect = check.get_rect(center=(sx + swatch_size // 2, swatch_y + swatch_size // 2))
                self.screen.blit(check, check_rect)

        # Error message
        if self.add_child_error:
            err = self.font_body.render(self.add_child_error, True, Theme.DANGER)
            err_rect = err.get_rect(centerx=cx, y=530)
            self.screen.blit(err, err_rect)

        # Submit button
        submit_rect = pygame.Rect(cx - 120, 560, 240, 55)
        draw_rounded_rect(self.screen, submit_rect, Theme.SUCCESS, 14)
        submit_text = self.font_button.render("Let's Go!", True, Theme.TEXT_PRIMARY)
        self.screen.blit(submit_text, submit_text.get_rect(center=submit_rect.center))

        # Back button
        back_rect = pygame.Rect(cx - 120, 630, 240, 45)
        draw_rounded_rect(self.screen, back_rect, Theme.CARD_BG, 10, 1, Theme.CARD_BORDER)
        back_text = self.font_body.render("← Back", True, Theme.TEXT_SECONDARY)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))

    # ─── STATE: MODULE SELECTION ──────────────────────────────

    def _handle_module_select_event(self, event):
        """Handle events on the module selection screen."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = self.STATE_CHILD_SELECT
                self.selected_child = None
                self.screen_alpha = 0.0
                self.hover_index = -1
                return

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # Check module cards
            for i, module_name in enumerate(self.module_order):
                card_rect = self._get_module_card_rect(i)
                if card_rect.collidepoint(mx, my):
                    self._launch_module(module_name)
                    return

            # Back button
            back_rect = pygame.Rect(30, 30, 120, 40)
            if back_rect.collidepoint(mx, my):
                self.state = self.STATE_CHILD_SELECT
                self.selected_child = None
                self.screen_alpha = 0.0
                self.hover_index = -1

            # Dashboard button — only fire once, guard with flag
            dash_rect = pygame.Rect(Theme.WIDTH - 220, Theme.HEIGHT - 70, 190, 45)
            if dash_rect.collidepoint(mx, my) and not getattr(self, '_dash_launching', False):
                self._dash_launching = True
                self._show_dashboard_generating_message()
                pygame.display.flip()
                pygame.time.wait(100)
                self._launch_dashboard()
                pygame.event.clear()  # flush any queued events accumulated during launch wait
                self._dash_launching = False
                return

        elif event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            self.hover_index = -1
            for i in range(len(self.module_order)):
                card_rect = self._get_module_card_rect(i)
                if card_rect.collidepoint(mx, my):
                    self.hover_index = i
                    break

    def _get_module_card_rect(self, index: int) -> pygame.Rect:
        """Calculate rect for a module card in a 4-3 grid layout."""
        cols = 4
        card_w = 260
        card_h = 200
        gap_x = 25
        gap_y = 30

        row = index // cols
        col = index % cols

        # Row 1: 4 cards, Row 2: 3 cards (centred)
        if row == 0:
            total_w = cols * card_w + (cols - 1) * gap_x
        else:
            items_in_row = len(self.module_order) - cols
            total_w = items_in_row * card_w + (items_in_row - 1) * gap_x

        start_x = (Theme.WIDTH - total_w) // 2
        start_y = 220

        x = start_x + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)

        return pygame.Rect(x, y, card_w, card_h)

    def _draw_module_select(self):
        """Draw the module selection screen."""
        # Back button
        back_rect = pygame.Rect(30, 30, 120, 40)
        draw_rounded_rect(self.screen, back_rect, Theme.CARD_BG, 8, 1, Theme.CARD_BORDER)
        back_text = self.font_small.render("← Back", True, Theme.TEXT_SECONDARY)
        self.screen.blit(back_text, back_text.get_rect(center=back_rect.center))

        # Greeting with child name
        if self.selected_child:
            greeting = self.font_title.render(
                f"Hi, {self.selected_child.name}!", True, Theme.TEXT_PRIMARY
            )
        else:
            greeting = self.font_title.render("Choose a Game!", True, Theme.TEXT_PRIMARY)
        greet_rect = greeting.get_rect(centerx=Theme.WIDTH // 2, y=50)
        self.screen.blit(greeting, greet_rect)

        # Subtitle
        sub = self.font_subtitle.render("What would you like to learn today?", True, Theme.TEXT_SECONDARY)
        sub_rect = sub.get_rect(centerx=Theme.WIDTH // 2, y=120)
        self.screen.blit(sub, sub_rect)

        # Decorative line
        line_w = 350
        pygame.draw.line(self.screen, Theme.PRIMARY,
                         (Theme.WIDTH // 2 - line_w // 2, 170),
                         (Theme.WIDTH // 2 + line_w // 2, 170), 2)

        # Module cards in 3×2 grid
        for i, module_name in enumerate(self.module_order):
            self._draw_module_card(i, module_name)

        # XP display at bottom
        if self.selected_child:
            xp_text = self.font_body.render(
                f"⭐ {self.selected_child.total_xp} XP  •  "
                f"{len(self.selected_child.session_ids)} sessions  •  "
                f"{len(self.selected_child.badges)} badges",
                True, Theme.TEXT_MUTED
            )
            xp_rect = xp_text.get_rect(centerx=Theme.WIDTH // 2, y=Theme.HEIGHT - 50)
            self.screen.blit(xp_text, xp_rect)

        # Dashboard button (bottom-right)
        dash_rect = pygame.Rect(Theme.WIDTH - 220, Theme.HEIGHT - 70, 190, 45)
        dash_color = (60, 90, 140)
        draw_rounded_rect(self.screen, dash_rect, dash_color, 10, 1, Theme.PRIMARY)
        dash_text = self.font_small.render("[*] Dashboard", True, Theme.PRIMARY)
        self.screen.blit(dash_text, dash_text.get_rect(center=dash_rect.center))

    def _draw_module_card(self, index: int, module_name: str):
        """Draw a single module card."""
        rect = self._get_module_card_rect(index)
        is_hover = self.hover_index == index

        module_color = Theme.MODULE_COLOURS[module_name]
        grow = Theme.HOVER_GROW if is_hover else 0
        card_rect = (rect.x - grow, rect.y - grow, rect.w + grow * 2, rect.h + grow * 2)

        # Card background
        bg_color = lerp_color(Theme.CARD_BG, module_color, 0.15 if not is_hover else 0.3)
        border_color = module_color if is_hover else lerp_color(Theme.CARD_BORDER, module_color, 0.3)
        draw_rounded_rect(self.screen, card_rect, bg_color, Theme.CARD_RADIUS, 2, border_color)

        # Hover glow effect
        if is_hover:
            glow_surf = pygame.Surface((rect.w + 20, rect.h + 20), pygame.SRCALPHA)
            draw_rounded_rect(glow_surf, (0, 0, rect.w + 20, rect.h + 20),
                              (*module_color, 30), Theme.CARD_RADIUS + 4)
            self.screen.blit(glow_surf, (rect.x - 10, rect.y - 10))

        cx = rect.centerx
        cy = rect.y

        # Module icon (emoji rendered as text)
        icon_text = Theme.MODULE_ICONS[module_name]
        icon = self.font_icon.render(icon_text, True, module_color)
        icon_rect = icon.get_rect(centerx=cx, y=cy + 20)
        self.screen.blit(icon, icon_rect)

        # Module name
        label = Theme.MODULE_LABELS[module_name]
        name_surf = self.font_button.render(label, True, Theme.TEXT_PRIMARY)
        name_rect = name_surf.get_rect(centerx=cx, y=cy + 90)
        self.screen.blit(name_surf, name_rect)

        # Description (clipped to card width)
        desc = Theme.MODULE_DESCRIPTIONS[module_name]
        desc_surf = self.font_small.render(desc, True, Theme.TEXT_MUTED)
        desc_rect = desc_surf.get_rect(centerx=cx, y=cy + 125)
        # Clip so text doesn't overflow outside card boundaries
        clip_rect = pygame.Rect(rect.x + 8, desc_rect.y, rect.w - 16, desc_rect.h)
        self.screen.set_clip(clip_rect)
        self.screen.blit(desc_surf, desc_rect)
        self.screen.set_clip(None)

        # Status indicator (coloured dot)
        status_color = Theme.SUCCESS  # Will show different colors when modules are built
        pygame.draw.circle(self.screen, status_color, (rect.x + rect.w - 20, rect.y + 20), 6)

        # Subtle bottom accent line
        accent_y = rect.y + rect.h - 4
        pygame.draw.line(self.screen, module_color,
                         (rect.x + 30, accent_y), (rect.x + rect.w - 30, accent_y), 3)

    # ─── DASHBOARD LAUNCH ─────────────────────────────────────

    def _show_dashboard_generating_message(self):
        """Display a 'Generating Dashboard...' overlay."""
        # Draw semi-transparent overlay
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((20, 30, 50))
        self.screen.blit(overlay, (0, 0))
        
        # Draw message box
        box_w, box_h = 500, 150
        box_x = (Theme.WIDTH - box_w) // 2
        box_y = (Theme.HEIGHT - box_h) // 2
        box_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        
        pygame.draw.rect(self.screen, (40, 60, 100), box_rect, border_radius=15)
        pygame.draw.rect(self.screen, Theme.PRIMARY, box_rect, 3, border_radius=15)
        
        # Draw text
        title = self.font_title.render("Generating Dashboard...", True, Theme.PRIMARY)
        title_rect = title.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2 - 20))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_body.render("Please wait, this may take a few seconds", True, Theme.TEXT_SECONDARY)
        subtitle_rect = subtitle.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2 + 20))
        self.screen.blit(subtitle, subtitle_rect)

    def _launch_dashboard(self):
        """Start the Dash dashboard server and open in browser."""
        import subprocess
        import webbrowser

        print("\n[Launcher] Launching Dashboard...")

        dash_app_path = os.path.join(PROJECT_ROOT, "dashboard", "dash_app_kid.py")
        if not os.path.exists(dash_app_path):
            print(f"[Launcher] ERROR: Dash app not found at {dash_app_path}")
            return

        # Check if Dash is already running by trying to connect
        dash_running = False
        try:
            import urllib.request
            urllib.request.urlopen("http://localhost:8050/", timeout=2)
            dash_running = True
            print("[Launcher] Dash server already running")
        except Exception:
            pass

        if not dash_running:
            # Start Dash server as a background subprocess
            try:
                # Store the process handle so it persists
                if not hasattr(self, '_dash_process') or self._dash_process is None or self._dash_process.poll() is not None:
                    print("[Launcher] Starting Dash server...")
                    self._dash_process = subprocess.Popen(
                        [sys.executable, dash_app_path],
                        cwd=PROJECT_ROOT,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                    )
                    # Wait a moment for the server to start
                    import time as _time
                    _time.sleep(3)

                    if self._dash_process.poll() is None:
                        print(f"[Launcher] Dash server started (PID: {self._dash_process.pid})")
                    else:
                        stderr = self._dash_process.stderr.read().decode() if self._dash_process.stderr else ""
                        print(f"[Launcher] Dash server failed: {stderr[:200]}")
                        return

            except Exception as e:
                print(f"[Launcher] Error starting Dash server: {e}")
                return

        # Open the dashboard in the default browser
        url = "http://localhost:8050"
        print(f"[Launcher] Opening dashboard in browser: {url}")
        webbrowser.open(url)

    # ─── MODULE LAUNCH ────────────────────────────────────────

    def _launch_module(self, module_name: str):
        """Launch a module and log the session when it returns."""
        if not self.selected_child:
            return

        print(f"\n[Launcher] Starting module: {module_name}")
        print(f"[Launcher] Child: {self.selected_child.name} (ID: {self.selected_child.child_id})")

        start_time = time.time()
        metrics = {}

        try:
            # Import and run the module
            if module_name == "ball_tracking":
                # Launch existing ball tracking game from src/
                self._launch_ball_tracking()
                metrics = {"game": "ball_tracking", "mode": "pygame"}
            elif module_name == "shape_matching":
                from modules.shape_matching.shape_game import run as run_module
                print("[Launcher] Shape Match: Using CV shape detection")
                metrics = run_module(self.selected_child.child_id) or {}
            elif module_name == "empathy_training":
                from modules.empathy_training.empathy_game import run as run_module
                metrics = run_module(self.selected_child.child_id) or {}
            elif module_name == "memory_game":
                from modules.memory_game.memory_game import run as run_module
                metrics = run_module(self.selected_child.child_id) or {}
            elif module_name == "reading":
                from modules.reading.reading_game import run as run_module
                metrics = run_module(self.selected_child.child_id) or {}
            elif module_name == "grab_sort":
                from modules.grab_sort.grab_sort_game import run as run_module
                print("[Launcher] Grab & Sort: Using API-integrated version")
                metrics = run_module(self.selected_child.child_id) or {}
            elif module_name == "whos_that":
                from modules.whos_that.whos_that_game import run as run_module
                metrics = run_module(self.selected_child.child_id) or {}
            else:
                print(f"[Launcher] Unknown module: {module_name}")
                return

        except ImportError:
            print(f"[Launcher] Module '{module_name}' is not yet implemented.")
            self._show_coming_soon(module_name)
            return
        except Exception as e:
            print(f"[Launcher] Module '{module_name}' error: {e}")
            import traceback
            traceback.print_exc()
            metrics = {"error": str(e)}
        finally:
            # Always release camera resources to prevent lockout
            try:
                from core.camera_manager import CameraManager
                CameraManager.reset_instance()
            except Exception:
                pass
            try:
                import cv2
                cv2.destroyAllWindows()
            except Exception:
                pass

        # Calculate duration
        duration = time.time() - start_time

        # Log the session
        try:
            # Extract standard metrics to pass explicitly to the logger
            score = metrics.get("score", 0)
            accuracy = metrics.get("accuracy", 0.0)
            rounds = (
                metrics.get("rounds_played", 0)
                or metrics.get("rounds", 0)
                or metrics.get("total_attempts", 0)
                or 0
            )

            session_id = self.session_logger.log(
                child_id=self.selected_child.child_id,
                module_name=module_name,
                duration_seconds=duration,
                score=int(score) if score is not None else 0,
                accuracy=float(accuracy) if accuracy is not None else 0.0,
                rounds_played=int(rounds) if rounds is not None else 0,
                module_extras=metrics,
            )

            # Add session to child profile
            self.profile_manager.add_session_to_child(
                self.selected_child.child_id, session_id
            )

            # Refresh the profile data
            self.selected_child = self.profile_manager.get_child(
                self.selected_child.child_id
            )

            print(f"[Launcher] Session logged: {session_id} ({duration:.1f}s)")
        except Exception as e:
            print(f"[Launcher] Failed to log session: {e}")

        # Fully re-init pygame display (module called pygame.quit())
        self._reinit_display()

    def _launch_ball_tracking(self):
        """Launch the existing ball tracking game from src/."""
        import subprocess
        src_main = os.path.join(PROJECT_ROOT, "src", "main.py")
        print(f"[Launcher] Launching Ball Tracking Game: {src_main}")

        # Run the existing game as a subprocess so it has its own Pygame window
        # Use PROJECT_ROOT as cwd so assets/questions/ directory is found correctly
        # Use run() instead of Popen() to block until the game finishes,
        # so session duration is recorded correctly
        try:
            result = subprocess.run(
                [sys.executable, src_main, "--pygame"],
                cwd=PROJECT_ROOT,
            )
            print(f"[Launcher] Ball Tracking game finished (exit code: {result.returncode})")
        except Exception as e:
            print(f"[Launcher] Ball tracking game error: {e}")

    def _show_coming_soon(self, module_name: str):
        """Show a brief 'coming soon' overlay."""
        label = Theme.MODULE_LABELS.get(module_name, module_name)
        color = Theme.MODULE_COLOURS.get(module_name, Theme.PRIMARY)

        for frame in range(90):  # ~1.5 seconds at 60fps
            draw_gradient_bg(self.screen, Theme.BG_GRADIENT_TOP, Theme.BG_GRADIENT_BOT, Theme.BG_GRADIENT_MID)
            for p in self.particles:
                p.update(1 / 60)
                p.draw(self.screen)

            # Overlay
            overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            self.screen.blit(overlay, (0, 0))

            # Card
            card_w, card_h = 500, 250
            card_x = (Theme.WIDTH - card_w) // 2
            card_y = (Theme.HEIGHT - card_h) // 2
            draw_rounded_rect(self.screen, (card_x, card_y, card_w, card_h),
                              Theme.CARD_BG, 20, 2, color)

            # Icon
            icon = Theme.MODULE_ICONS.get(module_name, "[GAME]")
            icon_surf = self.font_huge.render(icon, True, color)
            icon_rect = icon_surf.get_rect(centerx=Theme.WIDTH // 2, y=card_y + 30)
            self.screen.blit(icon_surf, icon_rect)

            # Text
            title_surf = self.font_subtitle.render(f"{label}", True, Theme.TEXT_PRIMARY)
            title_rect = title_surf.get_rect(centerx=Theme.WIDTH // 2, y=card_y + 120)
            self.screen.blit(title_surf, title_rect)

            coming = self.font_body.render("Coming Soon!", True, color)
            coming_rect = coming.get_rect(centerx=Theme.WIDTH // 2, y=card_y + 165)
            self.screen.blit(coming, coming_rect)

            pygame.display.flip()
            self.clock.tick(Theme.FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
                if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return

    def _launch_teacher_admin(self):
        """Launch the Teacher Activity Manager (crud_page.py, port 8055)."""
        import subprocess
        import webbrowser
        import urllib.request
        import time as _time

        PORT = 8055
        print(f"\n[Launcher] Opening Teacher Activity Manager (port {PORT})...")

        # Check if already running
        try:
            urllib.request.urlopen(f"http://localhost:{PORT}/", timeout=2)
            print("[Launcher] Activity Manager already running")
            webbrowser.open(f"http://localhost:{PORT}")
            return
        except Exception:
            pass

        crud_path = os.path.join(PROJECT_ROOT, "dashboard", "crud_page.py")
        if not os.path.exists(crud_path):
            print(f"[Launcher] crud_page.py not found at {crud_path}")
            return

        try:
            self._teacher_process = subprocess.Popen(
                [sys.executable, crud_path],
                cwd=PROJECT_ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            _time.sleep(3)
            if self._teacher_process.poll() is None:
                print(f"[Launcher] Activity Manager started (PID: {self._teacher_process.pid})")
                webbrowser.open(f"http://localhost:{PORT}")
            else:
                stderr = self._teacher_process.stderr.read().decode(errors="replace")[:300]
                print(f"[Launcher] Activity Manager failed to start:\n{stderr}")
        except Exception as e:
            print(f"[Launcher] Error: {e}")


# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════

def main():
    """Launch the Smart Learning System."""
    print("=" * 60)
    print("  Smart Learning System for Early Education")
    print("  7 Modules — Ball · Pose · Empathy · Memory · Reading · Sort · Find")
    print("=" * 60)

    launcher = Launcher()
    launcher.run()


if __name__ == "__main__":
    main()
