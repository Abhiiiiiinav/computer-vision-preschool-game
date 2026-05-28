"""
Shape Matching Game Module — Camera-Based Shape Recognition Game
================================================================
Educational game where children find physical shapes from a box and
hold them to the camera. CV algorithms detect the shape and award
points based on similarity.

Usage:
    from modules.shape_matching.shape_game import run
    metrics = run(child_id="child_001")
"""

import pygame
import sys
import os
import math
import time
import random
from typing import Optional, Dict, List, Tuple

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("[ShapeGame] WARNING: opencv-python not installed. Camera mode unavailable.")

from modules.shape_matching.shape_detector import (
    ShapeDetector, SHAPES, SHAPE_NAMES, get_shape_info
)
from modules.shape_matching.color_detector import (
    ColorDetector, COLORS, COLOR_NAMES, get_color_info
)

# Child-friendly colors used in the color match game
GAME_COLORS = ["Red", "Orange", "Yellow", "Green", "Blue", "Purple", "Pink"]


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 30

    BG_TOP = (25, 30, 55)
    BG_BOT = (45, 55, 90)

    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 200, 230)
    TEXT_MUTED = (120, 140, 170)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (35, 45, 70)

    METER_LOW = (255, 100, 120)
    METER_MED = (255, 210, 70)
    METER_HIGH = (100, 220, 150)

    CARD_BG = (50, 60, 95)
    CARD_HOVER = (70, 80, 120)
    CARD_BORDER = (90, 105, 150)

    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


# ─── SIMILARITY METER ────────────────────────────────────
class SimilarityMeter:
    """Visual bar showing real-time shape match similarity."""

    def __init__(self, rect: pygame.Rect):
        self.rect = rect
        self.similarity = 0.0
        self.target_similarity = 0.0

    def update(self, similarity: float):
        self.target_similarity = max(0.0, min(1.0, similarity))
        # Smooth animation
        self.similarity += (self.target_similarity - self.similarity) * 0.15

    def draw(self, surface, fonts):
        # Background
        pygame.draw.rect(surface, (35, 35, 55), self.rect, border_radius=10)
        pygame.draw.rect(surface, (80, 90, 130), self.rect, 2, border_radius=10)

        if self.similarity > 0.01:
            fill_w = int(self.rect.width * self.similarity)
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_w, self.rect.height)

            if self.similarity < 0.5:
                color = Theme.METER_LOW
            elif self.similarity < 0.7:
                color = Theme.METER_MED
            else:
                color = Theme.METER_HIGH

            pygame.draw.rect(surface, color, fill_rect, border_radius=10)

        pct = f"{int(self.similarity * 100)}%"
        text = fonts["body"].render(pct, True, Theme.TEXT_PRIMARY)
        surface.blit(text, text.get_rect(center=self.rect.center))


# ─── HELPER DRAWING ──────────────────────────────────────
_gradient_cache = {}

def draw_gradient_bg(surface, top, bot):
    h = surface.get_height()
    w = surface.get_width()
    key = (w, h, top, bot)
    if key not in _gradient_cache:
        grad = pygame.Surface((w, h))
        for y in range(h):
            t = y / h
            color = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
            pygame.draw.line(grad, color, (0, y), (w, y))
        _gradient_cache[key] = grad
    surface.blit(_gradient_cache[key], (0, 0))


def draw_shape_on_surface(surface, shape_name: str, cx: int, cy: int,
                          size: int, color, thickness: int = 0):
    """Draw a geometric shape using Pygame primitives.

    Args:
        surface: Pygame surface
        shape_name: Shape to draw
        cx, cy: Center coordinates
        size: Radius / half-size
        color: RGB color tuple
        thickness: 0 = filled, >0 = outline
    """
    name = shape_name.lower()

    if name == "circle":
        pygame.draw.circle(surface, color, (cx, cy), size, thickness)

    elif name == "triangle":
        pts = []
        for i in range(3):
            angle = math.radians(i * 120 - 90)
            x = int(cx + size * math.cos(angle))
            y = int(cy + size * math.sin(angle))
            pts.append((x, y))
        if thickness == 0:
            pygame.draw.polygon(surface, color, pts)
        else:
            pygame.draw.polygon(surface, color, pts, thickness)

    elif name == "square":
        rect = pygame.Rect(cx - size, cy - size, size * 2, size * 2)
        pygame.draw.rect(surface, color, rect, thickness, border_radius=3)

    elif name == "rectangle":
        w = int(size * 1.4)
        h = int(size * 0.8)
        rect = pygame.Rect(cx - w, cy - h, w * 2, h * 2)
        pygame.draw.rect(surface, color, rect, thickness, border_radius=3)


# ═══════════════════════════════════════════════════════════════
# MAIN GAME
# ═══════════════════════════════════════════════════════════════

class ShapeGame:
    """Main game controller for shape matching."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_SUCCESS = "success"
    STATE_TIMEOUT = "timeout"
    STATE_GAME_OVER = "game_over"

    TOTAL_ROUNDS = 8
    ROUND_TIME = 30.0  # seconds per round
    SUCCESS_THRESHOLD = 0.70
    HOLD_TIME = 1.5  # seconds to hold shape for confirmation

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Camera
        self.camera = None
        self.cam_manager = None
        self.camera_available = False
        self.detector = ShapeDetector()

        # Game rounds — pick random shapes
        self.target_shapes = self._pick_shapes(self.TOTAL_ROUNDS)
        self.current_round = 0

        # Current round state
        self.target_shape = ""
        self.detected_shape = ""
        self.detected_contour = None
        self.current_similarity = 0.0
        self.hold_timer = 0.0  # how long shape held above threshold
        self.round_timer = self.ROUND_TIME

        # Scoring
        self.total_score = 0
        self.shapes_matched = 0
        self.similarity_scores: List[float] = []
        self.round_results: List[Dict] = []

        # UI
        self.ready_timer = 3.0
        self.transition_timer = 0.0
        self.similarity_meter = SimilarityMeter(pygame.Rect(50, 700, 400, 40))

        # Camera frame surface
        self.camera_surface = None

    def _pick_shapes(self, count: int) -> List[str]:
        """Pick random shapes for game rounds."""
        # Use only 4 basic shapes, allow repeats
        pool = ["Circle", "Triangle", "Square", "Rectangle"]
        shapes = []
        while len(shapes) < count:
            random.shuffle(pool)
            shapes.extend(pool)
        return shapes[:count]

    def _init_pygame(self):
        """Initialize Pygame window."""
        pygame.init()
        global _gradient_cache
        _gradient_cache.clear()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("[SHAPE] Shape Match")
        self.clock = pygame.time.Clock()

        family = None
        for f in Theme.FONT_FAMILIES:
            try:
                test = pygame.font.SysFont(f, 20)
                if test:
                    family = f
                    break
            except Exception:
                continue

        self.fonts = {
            "title":    pygame.font.SysFont(family, 48, bold=True),
            "subtitle": pygame.font.SysFont(family, 28),
            "body":     pygame.font.SysFont(family, 22),
            "small":    pygame.font.SysFont(family, 18),
            "hud":      pygame.font.SysFont(family, 24),
            "huge":     pygame.font.SysFont(family, 64, bold=True),
            "icon":     pygame.font.SysFont(family, 80, bold=True),
        }

    def _init_camera(self) -> bool:
        """Initialize camera via CameraManager singleton."""
        if not CV2_AVAILABLE:
            return False
        try:
            from core.camera_manager import CameraManager
            self.cam_manager = CameraManager.get_instance(
                camera_id=0, width=640, height=480
            )
            if self.cam_manager.is_opened():
                self.camera = True  # flag for compatibility checks
                print("[ShapeGame] Camera initialized via CameraManager")
                return True
            print("[ShapeGame] CameraManager failed to open camera")
            return False
        except Exception as e:
            print(f"[ShapeGame] Camera error: {e}")
            return False

    def _release_camera(self):
        if self.camera:
            try:
                from core.camera_manager import CameraManager
                CameraManager.reset_instance()
            except Exception:
                pass
            self.camera = None
            self.cam_manager = None

    def _start_round(self):
        """Start a new round."""
        if self.current_round >= len(self.target_shapes):
            self.state = self.STATE_GAME_OVER
            return

        self.target_shape = self.target_shapes[self.current_round]
        self.detected_shape = ""
        self.detected_contour = None
        self.current_similarity = 0.0
        self.hold_timer = 0.0
        self.round_timer = self.ROUND_TIME
        self.state = self.STATE_PLAYING

    def _update(self, dt: float):
        """Update game state."""
        if self.state == self.STATE_READY:
            self.ready_timer -= dt
            if self.ready_timer <= 0:
                self.camera_available = self._init_camera()
                if self.camera_available:
                    self._start_round()
                else:
                    # Switch to quiz fallback
                    self.state = self.STATE_GAME_OVER
                    print("[ShapeGame] No camera — will run quiz mode")

        elif self.state == self.STATE_PLAYING:
            self.round_timer -= dt

            # Process camera
            if self.camera_available and self.camera and self.cam_manager:
                frame = self.cam_manager.get_frame()
                if frame is not None:
                    # Flip for mirror
                    frame = cv2.flip(frame, 1)

                    # Detect shape
                    shape_name, contour, confidence = self.detector.detect_shape(frame)

                    if shape_name and shape_name != "Unknown":
                        self.detected_shape = shape_name
                        self.detected_contour = contour

                        # Calculate match similarity
                        self.current_similarity = self.detector.match_shape(
                            shape_name, self.target_shape, contour
                        )

                        # Draw detection overlay
                        self.detector.draw_detection(
                            frame, contour, shape_name, self.current_similarity
                        )

                        # Track hold time above threshold
                        if self.current_similarity >= self.SUCCESS_THRESHOLD:
                            self.hold_timer += dt
                        else:
                            self.hold_timer = max(0, self.hold_timer - dt * 0.5)

                        # Success if held long enough
                        if self.hold_timer >= self.HOLD_TIME:
                            self._round_success()
                    else:
                        self.detected_shape = ""
                        self.current_similarity = 0.0
                        self.hold_timer = max(0, self.hold_timer - dt * 2)

                    # Convert frame to pygame surface
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_resized = cv2.resize(frame_rgb, (440, 340))
                    self.camera_surface = pygame.surfarray.make_surface(
                        frame_resized.swapaxes(0, 1)
                    )

            self.similarity_meter.update(self.current_similarity)

            # Timeout
            if self.round_timer <= 0:
                self._round_timeout()

        elif self.state in (self.STATE_SUCCESS, self.STATE_TIMEOUT):
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self.current_round += 1
                if self.current_round >= len(self.target_shapes):
                    self.state = self.STATE_GAME_OVER
                else:
                    self._start_round()

    def _round_success(self):
        """Handle round success."""
        # Score based on similarity tier
        if self.current_similarity >= 0.90:
            points = 100
        elif self.current_similarity >= 0.70:
            points = 60
        else:
            points = 30

        self.total_score += points
        self.shapes_matched += 1
        self.similarity_scores.append(self.current_similarity)
        self.round_results.append({
            "target": self.target_shape,
            "detected": self.detected_shape,
            "similarity": self.current_similarity,
            "points": points,
            "result": "matched",
        })

        self.state = self.STATE_SUCCESS
        self.transition_timer = 2.5

    def _round_timeout(self):
        """Handle round timeout."""
        self.similarity_scores.append(self.current_similarity)
        self.round_results.append({
            "target": self.target_shape,
            "detected": self.detected_shape or "None",
            "similarity": self.current_similarity,
            "points": 0,
            "result": "timeout",
        })

        self.state = self.STATE_TIMEOUT
        self.transition_timer = 2.0

    # ─── DRAWING ──────────────────────────────────────────

    def _draw(self):
        draw_gradient_bg(self.screen, Theme.BG_TOP, Theme.BG_BOT)

        if self.state == self.STATE_READY:
            self._draw_ready()
        elif self.state == self.STATE_PLAYING:
            self._draw_playing()
        elif self.state == self.STATE_SUCCESS:
            self._draw_playing()
            self._draw_success_overlay()
        elif self.state == self.STATE_TIMEOUT:
            self._draw_playing()
            self._draw_timeout_overlay()
        elif self.state == self.STATE_GAME_OVER:
            self._draw_game_over()

    def _draw_hud(self):
        """Draw top HUD bar."""
        hud = pygame.Rect(0, 0, Theme.WIDTH, 60)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud)

        # Round
        rnd_text = f"Round {self.current_round + 1}/{len(self.target_shapes)}"
        rnd = self.fonts["hud"].render(rnd_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(rnd, (20, 18))

        # Score
        score = self.fonts["hud"].render(f"Score: {self.total_score}", True, Theme.GOLD)
        score_rect = score.get_rect(centerx=Theme.WIDTH // 2, centery=30)
        self.screen.blit(score, score_rect)

        # Timer
        timer_color = Theme.DANGER if self.round_timer < 10 else Theme.TEXT_SECONDARY
        timer = self.fonts["hud"].render(f"Time: {int(self.round_timer)}s", True, timer_color)
        timer_rect = timer.get_rect(right=Theme.WIDTH - 20, centery=30)
        self.screen.blit(timer, timer_rect)

    def _draw_ready(self):
        """Draw start screen."""
        title = self.fonts["huge"].render("Shape Match", True, Theme.GOLD)
        self.screen.blit(title, title.get_rect(centerx=Theme.WIDTH // 2, y=120))

        # Draw shapes around the title
        shapes_preview = ["Circle", "Triangle", "Square", "Rectangle"]
        for i, s in enumerate(shapes_preview):
            info = get_shape_info(s)
            x = 200 + i * 150
            draw_shape_on_surface(self.screen, s, x, 300, 35,
                                  info["color"] if info else Theme.TEXT_PRIMARY, 3)

        instructions = [
            "Find the shape shown on screen from your box!",
            "Hold it up to the camera to score points.",
            f"Match {self.SUCCESS_THRESHOLD*100:.0f}% similarity to succeed!",
        ]
        y = 400
        for line in instructions:
            surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            self.screen.blit(surf, surf.get_rect(centerx=Theme.WIDTH // 2, y=y))
            y += 45

        # Loading
        loading = self.fonts["body"].render("Initializing camera...", True, Theme.TEXT_MUTED)
        self.screen.blit(loading, loading.get_rect(centerx=Theme.WIDTH // 2, y=600))

    def _draw_playing(self):
        """Draw the main gameplay screen."""
        self._draw_hud()

        shape_info = get_shape_info(self.target_shape)
        shape_color = shape_info["color"] if shape_info else Theme.TEXT_PRIMARY

        # ── Left side: Target shape ──
        left_panel = pygame.Rect(30, 80, 480, 580)
        pygame.draw.rect(self.screen, Theme.CARD_BG, left_panel, border_radius=16)
        pygame.draw.rect(self.screen, shape_color, left_panel, 2, border_radius=16)

        # "Find this shape!" label
        find_label = self.fonts["subtitle"].render("Find this shape!", True, Theme.TEXT_SECONDARY)
        self.screen.blit(find_label, find_label.get_rect(centerx=left_panel.centerx, y=95))

        # Shape name
        name_surf = self.fonts["title"].render(self.target_shape, True, shape_color)
        self.screen.blit(name_surf, name_surf.get_rect(centerx=left_panel.centerx, y=135))

        # Draw large target shape
        draw_shape_on_surface(self.screen, self.target_shape,
                              left_panel.centerx, 330, 100, shape_color, 4)

        # Hold progress bar (below shape)
        if self.hold_timer > 0:
            hold_bg = pygame.Rect(left_panel.centerx - 100, 470, 200, 16)
            pygame.draw.rect(self.screen, (40, 40, 60), hold_bg, border_radius=6)
            hold_fill = pygame.Rect(hold_bg.x, hold_bg.y,
                                    int(200 * min(1.0, self.hold_timer / self.HOLD_TIME)), 16)
            fill_color = Theme.SUCCESS if self.hold_timer >= self.HOLD_TIME * 0.8 else Theme.GOLD
            pygame.draw.rect(self.screen, fill_color, hold_fill, border_radius=6)

            hold_label = self.fonts["small"].render("Hold steady...", True, Theme.TEXT_MUTED)
            self.screen.blit(hold_label,
                             hold_label.get_rect(centerx=left_panel.centerx, y=492))

        # Detection status
        if self.detected_shape:
            det_text = f"Detected: {self.detected_shape}"
            det_color = Theme.SUCCESS if self.detected_shape == self.target_shape else Theme.GOLD
        else:
            det_text = "Show a shape to the camera..."
            det_color = Theme.TEXT_MUTED

        det_surf = self.fonts["body"].render(det_text, True, det_color)
        self.screen.blit(det_surf, det_surf.get_rect(centerx=left_panel.centerx, y=530))

        # Similarity meter
        self.similarity_meter.rect = pygame.Rect(left_panel.x + 20, 580, 440, 35)
        meter_label = self.fonts["small"].render("Similarity:", True, Theme.TEXT_MUTED)
        self.screen.blit(meter_label, (left_panel.x + 20, 560))
        self.similarity_meter.draw(self.screen, self.fonts)

        # ── Right side: Camera feed ──
        right_panel = pygame.Rect(530, 80, 470, 580)
        pygame.draw.rect(self.screen, Theme.CARD_BG, right_panel, border_radius=16)
        pygame.draw.rect(self.screen, Theme.CARD_BORDER, right_panel, 2, border_radius=16)

        cam_label = self.fonts["subtitle"].render("Camera Feed", True, Theme.TEXT_SECONDARY)
        self.screen.blit(cam_label, cam_label.get_rect(centerx=right_panel.centerx, y=95))

        if self.camera_surface:
            cam_x = right_panel.centerx - 220
            cam_y = 130
            self.screen.blit(self.camera_surface, (cam_x, cam_y))
            # Camera border
            pygame.draw.rect(self.screen, shape_color,
                             (cam_x - 2, cam_y - 2, 444, 344), 2, border_radius=4)
        else:
            no_cam = self.fonts["body"].render("No camera feed", True, Theme.TEXT_MUTED)
            self.screen.blit(no_cam, no_cam.get_rect(center=right_panel.center))

        # Scoring guide
        guide_y = 510
        guide_label = self.fonts["small"].render("Scoring:", True, Theme.TEXT_MUTED)
        self.screen.blit(guide_label, (right_panel.x + 20, guide_y))
        tiers = [
            ("⭐ 100 pts", "> 90% match", Theme.GOLD),
            ("🔵  60 pts", "> 70% match", Theme.SUCCESS),
            ("🟡  30 pts", "> 50% match", Theme.METER_MED),
        ]
        for i, (label, desc, color) in enumerate(tiers):
            ty = guide_y + 25 + i * 25
            t_surf = self.fonts["small"].render(f"{label}  {desc}", True, color)
            self.screen.blit(t_surf, (right_panel.x + 20, ty))

    def _draw_success_overlay(self):
        """Draw success celebration overlay."""
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        # Get points from last result
        last = self.round_results[-1] if self.round_results else {}
        pts = last.get("points", 0)

        card_w, card_h = 400, 200
        cx = Theme.WIDTH // 2
        cy = Theme.HEIGHT // 2
        card = pygame.Rect(cx - card_w // 2, cy - card_h // 2, card_w, card_h)
        pygame.draw.rect(self.screen, Theme.CARD_BG, card, border_radius=20)
        pygame.draw.rect(self.screen, Theme.SUCCESS, card, 3, border_radius=20)

        # Celebration text
        great = self.fonts["title"].render("Great Job!", True, Theme.SUCCESS)
        self.screen.blit(great, great.get_rect(centerx=cx, y=cy - 70))

        matched = self.fonts["subtitle"].render(
            f"{self.target_shape} matched! +{pts} pts", True, Theme.GOLD
        )
        self.screen.blit(matched, matched.get_rect(centerx=cx, y=cy))

        sim_text = f"Similarity: {self.current_similarity*100:.0f}%"
        sim_surf = self.fonts["body"].render(sim_text, True, Theme.TEXT_SECONDARY)
        self.screen.blit(sim_surf, sim_surf.get_rect(centerx=cx, y=cy + 50))

    def _draw_timeout_overlay(self):
        """Draw timeout overlay."""
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        card_w, card_h = 400, 180
        cx = Theme.WIDTH // 2
        cy = Theme.HEIGHT // 2
        card = pygame.Rect(cx - card_w // 2, cy - card_h // 2, card_w, card_h)
        pygame.draw.rect(self.screen, Theme.CARD_BG, card, border_radius=20)
        pygame.draw.rect(self.screen, Theme.DANGER, card, 3, border_radius=20)

        timeout = self.fonts["title"].render("Time's Up!", True, Theme.DANGER)
        self.screen.blit(timeout, timeout.get_rect(centerx=cx, y=cy - 50))

        hint = self.fonts["body"].render(
            f"The shape was: {self.target_shape}", True, Theme.TEXT_SECONDARY
        )
        self.screen.blit(hint, hint.get_rect(centerx=cx, y=cy + 20))

    def _draw_game_over(self):
        """Draw game over summary screen."""
        cx = Theme.WIDTH // 2

        title = self.fonts["huge"].render("Game Complete!", True, Theme.GOLD)
        self.screen.blit(title, title.get_rect(centerx=cx, y=60))

        # Stats card
        card = pygame.Rect(cx - 250, 160, 500, 320)
        pygame.draw.rect(self.screen, Theme.CARD_BG, card, border_radius=16)
        pygame.draw.rect(self.screen, Theme.GOLD, card, 2, border_radius=16)

        avg_sim = (sum(self.similarity_scores) / len(self.similarity_scores) * 100) \
            if self.similarity_scores else 0
        best_sim = max(self.similarity_scores) * 100 if self.similarity_scores else 0
        accuracy = (self.shapes_matched / len(self.target_shapes) * 100) \
            if self.target_shapes else 0

        stats = [
            ("Total Score", f"{self.total_score}", Theme.GOLD),
            ("Shapes Matched", f"{self.shapes_matched}/{len(self.target_shapes)}", Theme.SUCCESS),
            ("Avg Similarity", f"{avg_sim:.0f}%", Theme.TEXT_PRIMARY),
            ("Best Similarity", f"{best_sim:.0f}%", Theme.TEXT_PRIMARY),
            ("Accuracy", f"{accuracy:.0f}%", Theme.SUCCESS if accuracy >= 50 else Theme.DANGER),
        ]

        y = 185
        for label, value, color in stats:
            lbl = self.fonts["body"].render(label, True, Theme.TEXT_SECONDARY)
            self.screen.blit(lbl, (card.x + 30, y))
            val = self.fonts["subtitle"].render(value, True, color)
            val_rect = val.get_rect(right=card.right - 30, y=y)
            self.screen.blit(val, val_rect)
            y += 55

        # Per-round breakdown
        if self.round_results:
            breakdown_y = 510
            brk_label = self.fonts["body"].render("Round Breakdown:", True, Theme.TEXT_MUTED)
            self.screen.blit(brk_label, (cx - 200, breakdown_y))

            for i, r in enumerate(self.round_results[:8]):
                ry = breakdown_y + 30 + i * 25
                result_icon = "[OK]" if r["result"] == "matched" else "[X]"
                result_color = Theme.SUCCESS if r["result"] == "matched" else Theme.DANGER
                line = f"{result_icon} {r['target']:10s}  → {r['detected']:10s}  {r['similarity']*100:.0f}%  +{r['points']}pts"
                line_surf = self.fonts["small"].render(line, True, result_color)
                self.screen.blit(line_surf, (cx - 200, ry))

        # Exit hint
        exit_hint = self.fonts["small"].render("Press ESC to exit", True, Theme.TEXT_MUTED)
        self.screen.blit(exit_hint, exit_hint.get_rect(centerx=cx, y=Theme.HEIGHT - 30))

    # ─── QUIZ FALLBACK ────────────────────────────────────

    def _run_quiz_mode(self) -> dict:
        """Run quiz fallback mode (no camera)."""
        print("[ShapeGame] Running quiz mode (no camera)")

        quiz_shapes = self._pick_shapes(8)
        quiz_round = 0
        quiz_correct = 0
        quiz_state = "playing"
        feedback_timer = 0.0
        feedback_msg = ""
        feedback_correct = False
        option_rects: List[pygame.Rect] = []
        options: List[str] = []
        correct_idx = 0

        def setup_round():
            nonlocal options, option_rects, correct_idx
            target = quiz_shapes[quiz_round]
            # Generate 4 options
            others = [s for s in SHAPE_NAMES if s != target]
            random.shuffle(others)
            options = [target] + others[:3]
            random.shuffle(options)
            correct_idx = options.index(target)

            card_w, card_h = 180, 200
            gap = 25
            total_w = 4 * card_w + 3 * gap
            start_x = (Theme.WIDTH - total_w) // 2
            option_rects.clear()
            for i in range(4):
                x = start_x + i * (card_w + gap)
                option_rects.append(pygame.Rect(x, 420, card_w, card_h))

        setup_round()

        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if quiz_state == "playing":
                        mx, my = event.pos
                        for i, rect in enumerate(option_rects):
                            if rect.collidepoint(mx, my):
                                if i == correct_idx:
                                    quiz_correct += 1
                                    feedback_msg = "Correct! Well done!"
                                    feedback_correct = True
                                else:
                                    feedback_msg = f"Not quite! It was {quiz_shapes[quiz_round]}"
                                    feedback_correct = False
                                quiz_state = "feedback"
                                feedback_timer = 2.0
                                break

            # Update
            if quiz_state == "feedback":
                feedback_timer -= dt
                if feedback_timer <= 0:
                    quiz_round += 1
                    if quiz_round >= len(quiz_shapes):
                        quiz_state = "game_over"
                        feedback_timer = 0.0
                    else:
                        quiz_state = "playing"
                        setup_round()
            elif quiz_state == "game_over":
                feedback_timer -= dt
                if feedback_timer < -3.0:
                    self.running = False

            # Draw
            draw_gradient_bg(self.screen, Theme.BG_TOP, Theme.BG_BOT)

            if quiz_state == "playing":
                # HUD
                hud = pygame.Rect(0, 0, Theme.WIDTH, 60)
                pygame.draw.rect(self.screen, Theme.HUD_BG, hud)
                rnd = self.fonts["hud"].render(
                    f"Round {quiz_round + 1}/{len(quiz_shapes)}", True, Theme.TEXT_PRIMARY
                )
                self.screen.blit(rnd, (20, 18))
                score = self.fonts["hud"].render(
                    f"Correct: {quiz_correct}", True, Theme.SUCCESS
                )
                self.screen.blit(score, score.get_rect(right=Theme.WIDTH - 20, centery=30))

                # Target
                target = quiz_shapes[quiz_round]
                target_info = get_shape_info(target)
                prompt = self.fonts["title"].render(
                    f"Which shape is a {target}?", True, Theme.GOLD
                )
                self.screen.blit(prompt, prompt.get_rect(centerx=Theme.WIDTH // 2, y=100))

                sub = self.fonts["subtitle"].render(
                    "Click the correct shape!", True, Theme.TEXT_SECONDARY
                )
                self.screen.blit(sub, sub.get_rect(centerx=Theme.WIDTH // 2, y=170))

                # Draw shape preview
                if target_info:
                    draw_shape_on_surface(
                        self.screen, target, Theme.WIDTH // 2, 290, 60,
                        target_info["color"], 4
                    )

                # Option cards
                mouse_pos = pygame.mouse.get_pos()
                for i, (opt, rect) in enumerate(zip(options, option_rects)):
                    hover = rect.collidepoint(mouse_pos)
                    bg = Theme.CARD_HOVER if hover else Theme.CARD_BG
                    border = Theme.GOLD if hover else Theme.CARD_BORDER
                    pygame.draw.rect(self.screen, bg, rect, border_radius=12)
                    pygame.draw.rect(self.screen, border, rect, 2 + (2 if hover else 0),
                                     border_radius=12)

                    opt_info = get_shape_info(opt)
                    draw_shape_on_surface(
                        self.screen, opt, rect.centerx, rect.centery - 20, 45,
                        opt_info["color"] if opt_info else Theme.TEXT_PRIMARY, 3
                    )

                    name_surf = self.fonts["small"].render(opt, True, Theme.TEXT_PRIMARY)
                    self.screen.blit(name_surf,
                                     name_surf.get_rect(centerx=rect.centerx, y=rect.bottom - 35))

            elif quiz_state == "feedback":
                msg_color = Theme.SUCCESS if feedback_correct else Theme.DANGER
                msg_surf = self.fonts["title"].render(feedback_msg, True, msg_color)
                self.screen.blit(msg_surf,
                                 msg_surf.get_rect(centerx=Theme.WIDTH // 2, y=300))

            elif quiz_state == "game_over":
                title = self.fonts["huge"].render("Quiz Complete!", True, Theme.GOLD)
                self.screen.blit(title, title.get_rect(centerx=Theme.WIDTH // 2, y=200))

                result = self.fonts["title"].render(
                    f"Score: {quiz_correct}/{len(quiz_shapes)}", True, Theme.SUCCESS
                )
                self.screen.blit(result,
                                 result.get_rect(centerx=Theme.WIDTH // 2, y=350))

                exit_text = self.fonts["body"].render(
                    "Returning to launcher...", True, Theme.TEXT_MUTED
                )
                self.screen.blit(exit_text,
                                 exit_text.get_rect(centerx=Theme.WIDTH // 2, y=450))

            pygame.display.flip()

        accuracy = (quiz_correct / len(quiz_shapes) * 100) if quiz_shapes else 0
        return {
            "shapes_attempted": len(quiz_shapes),
            "shapes_matched": quiz_correct,
            "avg_similarity": 0.0,
            "best_similarity": 0.0,
            "accuracy": round(accuracy, 1),
            "score": quiz_correct * 100,
            "mode": "quiz",
        }

    # ─── MAIN LOOP ────────────────────────────────────────

    def run_game(self) -> dict:
        """Run the game and return metrics."""
        self._init_pygame()

        try:
            while self.running:
                dt = self.clock.tick(Theme.FPS) / 1000.0

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            if self.state == self.STATE_GAME_OVER:
                                self.running = False
                            else:
                                # Skip to game over on ESC during play
                                self.state = self.STATE_GAME_OVER

                self._update(dt)
                self._draw()
                pygame.display.flip()

            # If camera wasn't available and no rounds ran, do quiz
            if not self.camera_available and not self.round_results:
                self.running = True
                metrics = self._run_quiz_mode()
                return metrics

            # Compute final metrics
            avg_sim = (sum(self.similarity_scores) / len(self.similarity_scores)) \
                if self.similarity_scores else 0
            best_sim = max(self.similarity_scores) if self.similarity_scores else 0
            accuracy = (self.shapes_matched / len(self.target_shapes) * 100) \
                if self.target_shapes else 0

            metrics = {
                "shapes_attempted": len(self.target_shapes),
                "shapes_matched": self.shapes_matched,
                "avg_similarity": round(avg_sim, 3),
                "best_similarity": round(best_sim, 3),
                "accuracy": round(accuracy, 1),
                "score": self.total_score,
                "mode": "camera",
                "rounds": self.round_results,
            }

            return metrics
        finally:
            # Always release camera, even on crash
            self._release_camera()
            pygame.quit()



# ═══════════════════════════════════════════════════════════════
# COLOR MATCH GAME
# ═══════════════════════════════════════════════════════════════

class ColorGame:
    """Color recognition game — hold colored objects to the camera."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_SUCCESS = "success"
    STATE_TIMEOUT = "timeout"
    STATE_GAME_OVER = "game_over"

    TOTAL_ROUNDS = 8
    ROUND_TIME = 25.0
    SUCCESS_THRESHOLD = 0.55
    HOLD_TIME = 1.2

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        self.camera = None
        self.cam_manager = None
        self.camera_available = False
        self.detector = ColorDetector(roi_fraction=0.45)

        self.target_colors = self._pick_colors(self.TOTAL_ROUNDS)
        self.current_round = 0

        self.target_color = ""
        self.detected_color = ""
        self.current_confidence = 0.0
        self.color_scores: Dict[str, float] = {}
        self.hold_timer = 0.0
        self.round_timer = self.ROUND_TIME

        self.total_score = 0
        self.colors_matched = 0
        self.round_results: List[Dict] = []

        self.ready_timer = 3.0
        self.transition_timer = 0.0
        self.camera_surface = None

    def _pick_colors(self, count: int) -> List[str]:
        pool = list(GAME_COLORS)
        colors = []
        while len(colors) < count:
            random.shuffle(pool)
            colors.extend(pool)
        return colors[:count]

    def _init_pygame(self):
        pygame.init()
        global _gradient_cache
        _gradient_cache.clear()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("[COLOR] Color Match")
        self.clock = pygame.time.Clock()

        family = None
        for f in Theme.FONT_FAMILIES:
            try:
                test = pygame.font.SysFont(f, 20)
                if test:
                    family = f
                    break
            except Exception:
                continue

        self.fonts = {
            "title":    pygame.font.SysFont(family, 48, bold=True),
            "subtitle": pygame.font.SysFont(family, 28),
            "body":     pygame.font.SysFont(family, 22),
            "small":    pygame.font.SysFont(family, 18),
            "hud":      pygame.font.SysFont(family, 24),
            "huge":     pygame.font.SysFont(family, 64, bold=True),
            "icon":     pygame.font.SysFont(family, 80, bold=True),
        }

    def _init_camera(self) -> bool:
        if not CV2_AVAILABLE:
            return False
        try:
            from core.camera_manager import CameraManager
            self.cam_manager = CameraManager.get_instance(camera_id=0, width=640, height=480)
            if self.cam_manager.is_opened():
                self.camera = True
                print("[ColorGame] Camera initialized")
                return True
            return False
        except Exception as e:
            print(f"[ColorGame] Camera error: {e}")
            return False

    def _release_camera(self):
        if self.camera:
            try:
                from core.camera_manager import CameraManager
                CameraManager.reset_instance()
            except Exception:
                pass
            self.camera = None
            self.cam_manager = None

    def _start_round(self):
        if self.current_round >= len(self.target_colors):
            self.state = self.STATE_GAME_OVER
            return
        self.target_color = self.target_colors[self.current_round]
        self.detected_color = ""
        self.current_confidence = 0.0
        self.color_scores = {}
        self.hold_timer = 0.0
        self.round_timer = self.ROUND_TIME
        self.detector.reset_history()
        self.state = self.STATE_PLAYING

    def _update(self, dt: float):
        if self.state == self.STATE_READY:
            self.ready_timer -= dt
            if self.ready_timer <= 0:
                self.camera_available = self._init_camera()
                if self.camera_available:
                    self._start_round()
                else:
                    self.state = self.STATE_GAME_OVER
                    print("[ColorGame] No camera -- quiz mode")

        elif self.state == self.STATE_PLAYING:
            self.round_timer -= dt

            if self.camera_available and self.camera and self.cam_manager:
                frame = self.cam_manager.get_frame()
                if frame is not None:
                    frame = cv2.flip(frame, 1)
                    color_name, confidence, scores = self.detector.detect_color(frame)
                    self.color_scores = scores

                    if color_name:
                        self.detected_color = color_name
                        self.current_confidence = confidence
                        self.detector.draw_detection(frame, color_name, confidence, scores)

                        if (color_name.lower() == self.target_color.lower() and
                                confidence >= self.SUCCESS_THRESHOLD):
                            self.hold_timer += dt
                        else:
                            self.hold_timer = max(0, self.hold_timer - dt * 0.5)

                        if self.hold_timer >= self.HOLD_TIME:
                            self._round_success()
                    else:
                        self.detected_color = ""
                        self.current_confidence = 0.0
                        self.hold_timer = max(0, self.hold_timer - dt * 2)

                    # Convert frame to pygame surface
                    try:
                        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        frame_resized = cv2.resize(frame_rgb, (440, 340))
                        frame_arr = np.ascontiguousarray(frame_resized.swapaxes(0, 1))
                        self.camera_surface = pygame.surfarray.make_surface(frame_arr)
                    except Exception:
                        try:
                            self.camera_surface = pygame.image.frombuffer(
                                frame_resized.tobytes(), (440, 340), "RGB"
                            )
                        except Exception:
                            pass

            if self.round_timer <= 0:
                self._round_timeout()

        elif self.state in (self.STATE_SUCCESS, self.STATE_TIMEOUT):
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self.current_round += 1
                if self.current_round >= len(self.target_colors):
                    self.state = self.STATE_GAME_OVER
                else:
                    self._start_round()

    def _round_success(self):
        if self.current_confidence >= 0.85:
            points = 100
        elif self.current_confidence >= 0.65:
            points = 70
        else:
            points = 40

        self.total_score += points
        self.colors_matched += 1
        self.round_results.append({
            "target": self.target_color,
            "detected": self.detected_color,
            "confidence": self.current_confidence,
            "points": points,
            "result": "matched",
        })
        self.state = self.STATE_SUCCESS
        self.transition_timer = 2.5

    def _round_timeout(self):
        self.round_results.append({
            "target": self.target_color,
            "detected": self.detected_color or "None",
            "confidence": self.current_confidence,
            "points": 0,
            "result": "timeout",
        })
        self.state = self.STATE_TIMEOUT
        self.transition_timer = 2.0

    # --- DRAWING ---

    def _draw(self):
        draw_gradient_bg(self.screen, Theme.BG_TOP, Theme.BG_BOT)
        if self.state == self.STATE_READY:
            self._draw_ready()
        elif self.state == self.STATE_PLAYING:
            self._draw_playing()
        elif self.state == self.STATE_SUCCESS:
            self._draw_playing()
            self._draw_success_overlay()
        elif self.state == self.STATE_TIMEOUT:
            self._draw_playing()
            self._draw_timeout_overlay()
        elif self.state == self.STATE_GAME_OVER:
            self._draw_game_over()

    def _draw_ready(self):
        title = self.fonts["huge"].render("Color Match", True, Theme.GOLD)
        self.screen.blit(title, title.get_rect(centerx=Theme.WIDTH // 2, y=100))

        # Color swatches preview
        swatch_size = 50
        gap = 18
        total_w = len(GAME_COLORS) * swatch_size + (len(GAME_COLORS) - 1) * gap
        start_x = (Theme.WIDTH - total_w) // 2
        for i, cname in enumerate(GAME_COLORS):
            cinfo = get_color_info(cname)
            if cinfo:
                x = start_x + i * (swatch_size + gap)
                rect = pygame.Rect(x, 250, swatch_size, swatch_size)
                pygame.draw.rect(self.screen, cinfo["rgb"], rect, border_radius=10)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=10)
                name_surf = self.fonts["small"].render(cname, True, Theme.TEXT_SECONDARY)
                self.screen.blit(name_surf,
                                 name_surf.get_rect(centerx=rect.centerx, y=rect.bottom + 5))

        instructions = [
            "Find a colored object and hold it to the camera!",
            "Match the target color to score points.",
            "Hold steady for 1 second to confirm!",
        ]
        y = 370
        for line in instructions:
            surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            self.screen.blit(surf, surf.get_rect(centerx=Theme.WIDTH // 2, y=y))
            y += 45

        loading = self.fonts["body"].render("Initializing camera...", True, Theme.TEXT_MUTED)
        self.screen.blit(loading, loading.get_rect(centerx=Theme.WIDTH // 2, y=560))

    def _draw_hud(self):
        hud = pygame.Rect(0, 0, Theme.WIDTH, 60)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud)
        rnd = self.fonts["hud"].render(
            f"Round {self.current_round + 1}/{len(self.target_colors)}",
            True, Theme.TEXT_PRIMARY)
        self.screen.blit(rnd, (20, 18))
        score = self.fonts["hud"].render(f"Score: {self.total_score}", True, Theme.GOLD)
        self.screen.blit(score, score.get_rect(centerx=Theme.WIDTH // 2, centery=30))
        timer_color = Theme.DANGER if self.round_timer < 10 else Theme.TEXT_SECONDARY
        timer = self.fonts["hud"].render(f"Time: {int(self.round_timer)}s", True, timer_color)
        self.screen.blit(timer, timer.get_rect(right=Theme.WIDTH - 20, centery=30))

    def _draw_playing(self):
        self._draw_hud()
        target_info = get_color_info(self.target_color)
        target_rgb = target_info["rgb"] if target_info else (200, 200, 200)

        # Left: Target color
        left_panel = pygame.Rect(30, 80, 480, 580)
        pygame.draw.rect(self.screen, Theme.CARD_BG, left_panel, border_radius=16)
        pygame.draw.rect(self.screen, target_rgb, left_panel, 2, border_radius=16)

        find_label = self.fonts["subtitle"].render("Find this color!", True, Theme.TEXT_SECONDARY)
        self.screen.blit(find_label, find_label.get_rect(centerx=left_panel.centerx, y=95))

        name_surf = self.fonts["title"].render(self.target_color, True, target_rgb)
        self.screen.blit(name_surf, name_surf.get_rect(centerx=left_panel.centerx, y=140))

        # Large color swatch
        swatch = pygame.Rect(left_panel.centerx - 80, 220, 160, 160)
        pygame.draw.rect(self.screen, target_rgb, swatch, border_radius=20)
        pygame.draw.rect(self.screen, (255, 255, 255), swatch, 3, border_radius=20)

        # Hold progress bar
        if self.hold_timer > 0:
            hold_bg = pygame.Rect(left_panel.centerx - 100, 410, 200, 16)
            pygame.draw.rect(self.screen, (40, 40, 60), hold_bg, border_radius=6)
            hold_fill = pygame.Rect(hold_bg.x, hold_bg.y,
                                    int(200 * min(1.0, self.hold_timer / self.HOLD_TIME)), 16)
            fill_color = Theme.SUCCESS if self.hold_timer >= self.HOLD_TIME * 0.8 else Theme.GOLD
            pygame.draw.rect(self.screen, fill_color, hold_fill, border_radius=6)
            hold_label = self.fonts["small"].render("Hold steady...", True, Theme.TEXT_MUTED)
            self.screen.blit(hold_label,
                             hold_label.get_rect(centerx=left_panel.centerx, y=432))

        # Detection status
        if self.detected_color:
            det_info = get_color_info(self.detected_color)
            det_rgb = det_info["rgb"] if det_info else Theme.TEXT_PRIMARY
            det_text = f"Detected: {self.detected_color}"
            is_match = self.detected_color.lower() == self.target_color.lower()
            det_color = Theme.SUCCESS if is_match else det_rgb
        else:
            det_text = "Show a colored object to the camera..."
            det_color = Theme.TEXT_MUTED

        det_surf = self.fonts["body"].render(det_text, True, det_color)
        self.screen.blit(det_surf, det_surf.get_rect(centerx=left_panel.centerx, y=470))

        # Confidence bar
        conf_bg = pygame.Rect(left_panel.x + 20, 520, 440, 30)
        pygame.draw.rect(self.screen, (35, 35, 55), conf_bg, border_radius=8)
        if self.current_confidence > 0.01:
            fill_w = int(conf_bg.width * self.current_confidence)
            fill_rect = pygame.Rect(conf_bg.x, conf_bg.y, fill_w, conf_bg.height)
            if self.current_confidence < 0.5:
                bar_color = Theme.METER_LOW
            elif self.current_confidence < 0.7:
                bar_color = Theme.METER_MED
            else:
                bar_color = Theme.METER_HIGH
            pygame.draw.rect(self.screen, bar_color, fill_rect, border_radius=8)
        pct = f"{int(self.current_confidence * 100)}%"
        pct_surf = self.fonts["body"].render(pct, True, Theme.TEXT_PRIMARY)
        self.screen.blit(pct_surf, pct_surf.get_rect(center=conf_bg.center))
        conf_label = self.fonts["small"].render("Confidence:", True, Theme.TEXT_MUTED)
        self.screen.blit(conf_label, (left_panel.x + 20, 500))

        # Top color scores
        top_y = 570
        top_label = self.fonts["small"].render("Color Analysis:", True, Theme.TEXT_MUTED)
        self.screen.blit(top_label, (left_panel.x + 20, top_y))
        sorted_scores = sorted(self.color_scores.items(), key=lambda x: x[1], reverse=True)[:4]
        for i, (cname, cval) in enumerate(sorted_scores):
            ci = get_color_info(cname)
            c_rgb = ci["rgb"] if ci else (180, 180, 180)
            ty = top_y + 22 + i * 18
            bar_w = int(180 * min(1.0, cval * 5))
            pygame.draw.rect(self.screen, c_rgb,
                             (left_panel.x + 80, ty + 2, max(1, bar_w), 12), border_radius=4)
            score_txt = self.fonts["small"].render(f"{cname}", True, Theme.TEXT_SECONDARY)
            self.screen.blit(score_txt, (left_panel.x + 20, ty))

        # Right: Camera feed
        right_panel = pygame.Rect(530, 80, 470, 580)
        pygame.draw.rect(self.screen, Theme.CARD_BG, right_panel, border_radius=16)
        pygame.draw.rect(self.screen, Theme.CARD_BORDER, right_panel, 2, border_radius=16)
        cam_label = self.fonts["subtitle"].render("Camera Feed", True, Theme.TEXT_SECONDARY)
        self.screen.blit(cam_label, cam_label.get_rect(centerx=right_panel.centerx, y=95))

        if self.camera_surface:
            cam_x = right_panel.centerx - 220
            cam_y = 130
            self.screen.blit(self.camera_surface, (cam_x, cam_y))
            pygame.draw.rect(self.screen, target_rgb,
                             (cam_x - 2, cam_y - 2, 444, 344), 2, border_radius=4)
        else:
            no_cam = self.fonts["body"].render("No camera feed", True, Theme.TEXT_MUTED)
            self.screen.blit(no_cam, no_cam.get_rect(center=right_panel.center))

        hint = self.fonts["small"].render(
            "Hold the object in the center rectangle!", True, Theme.TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(centerx=right_panel.centerx, y=490))

        # Scoring guide
        guide_y = 530
        guide_label = self.fonts["small"].render("Scoring:", True, Theme.TEXT_MUTED)
        self.screen.blit(guide_label, (right_panel.x + 20, guide_y))
        tiers = [
            ("100 pts", "> 85% confidence", Theme.GOLD),
            (" 70 pts", "> 65% confidence", Theme.SUCCESS),
            (" 40 pts", "> 55% confidence", Theme.METER_MED),
        ]
        for i, (label, desc, color) in enumerate(tiers):
            ty = guide_y + 25 + i * 22
            t_surf = self.fonts["small"].render(f"{label}  {desc}", True, color)
            self.screen.blit(t_surf, (right_panel.x + 20, ty))

    def _draw_success_overlay(self):
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        last = self.round_results[-1] if self.round_results else {}
        pts = last.get("points", 0)
        cx = Theme.WIDTH // 2
        cy = Theme.HEIGHT // 2

        card = pygame.Rect(cx - 220, cy - 100, 440, 200)
        pygame.draw.rect(self.screen, Theme.CARD_BG, card, border_radius=20)
        pygame.draw.rect(self.screen, Theme.SUCCESS, card, 3, border_radius=20)

        great = self.fonts["title"].render("Correct!", True, Theme.SUCCESS)
        self.screen.blit(great, great.get_rect(centerx=cx, y=cy - 70))

        target_info = get_color_info(self.target_color)
        target_rgb = target_info["rgb"] if target_info else (255, 255, 255)
        swatch = pygame.Rect(cx - 20, cy - 10, 40, 40)
        pygame.draw.rect(self.screen, target_rgb, swatch, border_radius=8)
        pygame.draw.rect(self.screen, (255, 255, 255), swatch, 2, border_radius=8)

        matched = self.fonts["subtitle"].render(
            f"{self.target_color} found! +{pts} pts", True, Theme.GOLD)
        self.screen.blit(matched, matched.get_rect(centerx=cx, y=cy + 40))

    def _draw_timeout_overlay(self):
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        cx = Theme.WIDTH // 2
        cy = Theme.HEIGHT // 2
        card = pygame.Rect(cx - 200, cy - 90, 400, 180)
        pygame.draw.rect(self.screen, Theme.CARD_BG, card, border_radius=20)
        pygame.draw.rect(self.screen, Theme.DANGER, card, 3, border_radius=20)

        timeout = self.fonts["title"].render("Time's Up!", True, Theme.DANGER)
        self.screen.blit(timeout, timeout.get_rect(centerx=cx, y=cy - 60))

        hint = self.fonts["body"].render(
            f"The color was: {self.target_color}", True, Theme.TEXT_SECONDARY)
        self.screen.blit(hint, hint.get_rect(centerx=cx, y=cy + 20))

    def _draw_game_over(self):
        cx = Theme.WIDTH // 2
        title = self.fonts["huge"].render("Color Match Complete!", True, Theme.GOLD)
        self.screen.blit(title, title.get_rect(centerx=cx, y=60))

        card = pygame.Rect(cx - 250, 160, 500, 280)
        pygame.draw.rect(self.screen, Theme.CARD_BG, card, border_radius=16)
        pygame.draw.rect(self.screen, Theme.GOLD, card, 2, border_radius=16)

        accuracy = (self.colors_matched / len(self.target_colors) * 100) \
            if self.target_colors else 0

        stats = [
            ("Total Score", f"{self.total_score}", Theme.GOLD),
            ("Colors Matched", f"{self.colors_matched}/{len(self.target_colors)}", Theme.SUCCESS),
            ("Accuracy", f"{accuracy:.0f}%",
             Theme.SUCCESS if accuracy >= 50 else Theme.DANGER),
        ]
        y = 185
        for label, value, color in stats:
            lbl = self.fonts["body"].render(label, True, Theme.TEXT_SECONDARY)
            self.screen.blit(lbl, (card.x + 30, y))
            val = self.fonts["subtitle"].render(value, True, color)
            self.screen.blit(val, val.get_rect(right=card.right - 30, y=y))
            y += 60

        if self.round_results:
            breakdown_y = 470
            for i, r in enumerate(self.round_results[:8]):
                ry = breakdown_y + i * 25
                icon = "[OK]" if r["result"] == "matched" else "[X]"
                rc = Theme.SUCCESS if r["result"] == "matched" else Theme.DANGER
                line = f"{icon} {r['target']:8s} -> {r['detected']:8s} {r['confidence']*100:.0f}% +{r['points']}pts"
                self.screen.blit(self.fonts["small"].render(line, True, rc), (cx - 200, ry))

        exit_hint = self.fonts["small"].render("Press ESC to exit", True, Theme.TEXT_MUTED)
        self.screen.blit(exit_hint, exit_hint.get_rect(centerx=cx, y=Theme.HEIGHT - 30))

    # --- QUIZ FALLBACK ---

    def _run_quiz_mode(self) -> dict:
        """Color quiz mode (no camera)."""
        print("[ColorGame] Running quiz mode")
        quiz_colors = self._pick_colors(8)
        quiz_round = 0
        quiz_correct = 0
        quiz_state = "playing"
        feedback_timer = 0.0
        feedback_msg = ""
        feedback_correct = False
        option_rects: List[pygame.Rect] = []
        options: List[str] = []
        correct_idx = 0

        def setup_round():
            nonlocal options, option_rects, correct_idx
            target = quiz_colors[quiz_round]
            others = [c for c in GAME_COLORS if c != target]
            random.shuffle(others)
            options = [target] + others[:3]
            random.shuffle(options)
            correct_idx = options.index(target)
            card_w, card_h = 160, 180
            gap = 25
            total_w = 4 * card_w + 3 * gap
            sx = (Theme.WIDTH - total_w) // 2
            option_rects.clear()
            for i in range(4):
                x = sx + i * (card_w + gap)
                option_rects.append(pygame.Rect(x, 420, card_w, card_h))

        setup_round()

        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if quiz_state == "playing":
                        mx, my = event.pos
                        for i, rect in enumerate(option_rects):
                            if rect.collidepoint(mx, my):
                                if i == correct_idx:
                                    quiz_correct += 1
                                    feedback_msg = "Correct!"
                                    feedback_correct = True
                                else:
                                    feedback_msg = f"It was {quiz_colors[quiz_round]}"
                                    feedback_correct = False
                                quiz_state = "feedback"
                                feedback_timer = 2.0
                                break

            if quiz_state == "feedback":
                feedback_timer -= dt
                if feedback_timer <= 0:
                    quiz_round += 1
                    if quiz_round >= len(quiz_colors):
                        quiz_state = "game_over"
                    else:
                        quiz_state = "playing"
                        setup_round()
            elif quiz_state == "game_over":
                feedback_timer -= dt
                if feedback_timer < -3.0:
                    self.running = False

            draw_gradient_bg(self.screen, Theme.BG_TOP, Theme.BG_BOT)

            if quiz_state == "playing":
                hud = pygame.Rect(0, 0, Theme.WIDTH, 60)
                pygame.draw.rect(self.screen, Theme.HUD_BG, hud)
                rnd = self.fonts["hud"].render(
                    f"Round {quiz_round + 1}/{len(quiz_colors)}", True, Theme.TEXT_PRIMARY)
                self.screen.blit(rnd, (20, 18))

                target = quiz_colors[quiz_round]
                ti = get_color_info(target)
                prompt = self.fonts["title"].render(
                    f"Which is {target}?", True, Theme.GOLD)
                self.screen.blit(prompt, prompt.get_rect(centerx=Theme.WIDTH // 2, y=100))

                if ti:
                    sw = pygame.Rect(Theme.WIDTH // 2 - 40, 200, 80, 80)
                    pygame.draw.rect(self.screen, ti["rgb"], sw, border_radius=12)
                    pygame.draw.rect(self.screen, (255, 255, 255), sw, 3, border_radius=12)

                sub = self.fonts["subtitle"].render(
                    "Click the matching color!", True, Theme.TEXT_SECONDARY)
                self.screen.blit(sub, sub.get_rect(centerx=Theme.WIDTH // 2, y=310))

                mouse_pos = pygame.mouse.get_pos()
                for i, (opt, rect) in enumerate(zip(options, option_rects)):
                    hover = rect.collidepoint(mouse_pos)
                    bg = Theme.CARD_HOVER if hover else Theme.CARD_BG
                    border = Theme.GOLD if hover else Theme.CARD_BORDER
                    pygame.draw.rect(self.screen, bg, rect, border_radius=12)
                    pygame.draw.rect(self.screen, border, rect, 2 + (2 if hover else 0),
                                     border_radius=12)
                    oi = get_color_info(opt)
                    if oi:
                        s = pygame.Rect(rect.centerx - 30, rect.centery - 35, 60, 60)
                        pygame.draw.rect(self.screen, oi["rgb"], s, border_radius=10)
                        pygame.draw.rect(self.screen, (255, 255, 255), s, 2, border_radius=10)
                    name_surf = self.fonts["small"].render(opt, True, Theme.TEXT_PRIMARY)
                    self.screen.blit(name_surf,
                                     name_surf.get_rect(centerx=rect.centerx, y=rect.bottom - 35))

            elif quiz_state == "feedback":
                msg_color = Theme.SUCCESS if feedback_correct else Theme.DANGER
                msg_surf = self.fonts["title"].render(feedback_msg, True, msg_color)
                self.screen.blit(msg_surf,
                                 msg_surf.get_rect(centerx=Theme.WIDTH // 2, y=300))
            elif quiz_state == "game_over":
                t = self.fonts["huge"].render("Quiz Complete!", True, Theme.GOLD)
                self.screen.blit(t, t.get_rect(centerx=Theme.WIDTH // 2, y=200))
                result = self.fonts["title"].render(
                    f"Score: {quiz_correct}/{len(quiz_colors)}", True, Theme.SUCCESS)
                self.screen.blit(result, result.get_rect(centerx=Theme.WIDTH // 2, y=350))

            pygame.display.flip()

        accuracy = (quiz_correct / len(quiz_colors) * 100) if quiz_colors else 0
        return {
            "colors_attempted": len(quiz_colors),
            "colors_matched": quiz_correct,
            "accuracy": round(accuracy, 1),
            "score": quiz_correct * 100,
            "mode": "quiz",
        }

    # --- MAIN LOOP ---

    def run_game(self) -> dict:
        self._init_pygame()
        try:
            while self.running:
                dt = self.clock.tick(Theme.FPS) / 1000.0
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            if self.state == self.STATE_GAME_OVER:
                                self.running = False
                            else:
                                self.state = self.STATE_GAME_OVER

                self._update(dt)
                self._draw()
                pygame.display.flip()

            if not self.camera_available and not self.round_results:
                self.running = True
                return self._run_quiz_mode()

            accuracy = (self.colors_matched / len(self.target_colors) * 100) \
                if self.target_colors else 0
            return {
                "colors_attempted": len(self.target_colors),
                "colors_matched": self.colors_matched,
                "accuracy": round(accuracy, 1),
                "score": self.total_score,
                "mode": "camera",
                "rounds": self.round_results,
            }
        finally:
            self._release_camera()
            pygame.quit()


# ===============================================================
# MODE SELECTION SCREEN
# ===============================================================

def _show_mode_select() -> str:
    """Show a mode selection screen: Shape Match or Color Match.
    Returns 'shape' or 'color'.
    """
    pygame.init()
    global _gradient_cache
    _gradient_cache.clear()
    screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
    pygame.display.set_caption("[SHAPE] Select Mode")
    clock = pygame.time.Clock()

    family = None
    for f in Theme.FONT_FAMILIES:
        try:
            test = pygame.font.SysFont(f, 20)
            if test:
                family = f
                break
        except Exception:
            continue

    fonts = {
        "title":    pygame.font.SysFont(family, 48, bold=True),
        "subtitle": pygame.font.SysFont(family, 28),
        "body":     pygame.font.SysFont(family, 22),
        "small":    pygame.font.SysFont(family, 18),
        "huge":     pygame.font.SysFont(family, 56, bold=True),
    }

    card_w, card_h = 380, 380
    gap = 60
    total_w = 2 * card_w + gap
    start_x = (Theme.WIDTH - total_w) // 2
    card_y = 220

    shape_card = pygame.Rect(start_x, card_y, card_w, card_h)
    color_card = pygame.Rect(start_x + card_w + gap, card_y, card_w, card_h)

    selected = None

    while selected is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return "shape"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return "shape"
                elif event.key == pygame.K_1:
                    selected = "shape"
                elif event.key == pygame.K_2:
                    selected = "color"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if shape_card.collidepoint(mx, my):
                    selected = "shape"
                elif color_card.collidepoint(mx, my):
                    selected = "color"

        mouse_pos = pygame.mouse.get_pos()
        draw_gradient_bg(screen, Theme.BG_TOP, Theme.BG_BOT)

        # Title
        title = fonts["huge"].render("Choose Your Game!", True, Theme.GOLD)
        screen.blit(title, title.get_rect(centerx=Theme.WIDTH // 2, y=80))
        sub = fonts["subtitle"].render("Pick a mode to play", True, Theme.TEXT_SECONDARY)
        screen.blit(sub, sub.get_rect(centerx=Theme.WIDTH // 2, y=160))

        # Shape Card
        s_hover = shape_card.collidepoint(mouse_pos)
        s_bg = Theme.CARD_HOVER if s_hover else Theme.CARD_BG
        s_border = Theme.GOLD if s_hover else Theme.CARD_BORDER
        pygame.draw.rect(screen, s_bg, shape_card, border_radius=20)
        pygame.draw.rect(screen, s_border, shape_card, 3 if s_hover else 2, border_radius=20)

        shapes_to_draw = ["Circle", "Triangle", "Square", "Rectangle"]
        shape_colors = [(255, 100, 100), (100, 255, 100), (100, 150, 255), (180, 100, 255)]
        for i, (sname, scol) in enumerate(zip(shapes_to_draw, shape_colors)):
            sx = shape_card.x + 55 + i * 80
            draw_shape_on_surface(screen, sname, sx, shape_card.y + 120, 28, scol, 3)

        s_title = fonts["title"].render("Shape Match", True, (100, 220, 255))
        screen.blit(s_title, s_title.get_rect(centerx=shape_card.centerx, y=shape_card.y + 200))
        s_desc1 = fonts["body"].render("Identify shapes with", True, Theme.TEXT_SECONDARY)
        s_desc2 = fonts["body"].render("camera recognition", True, Theme.TEXT_SECONDARY)
        screen.blit(s_desc1, s_desc1.get_rect(centerx=shape_card.centerx, y=shape_card.y + 260))
        screen.blit(s_desc2, s_desc2.get_rect(centerx=shape_card.centerx, y=shape_card.y + 288))
        s_key = fonts["small"].render("Press 1 or Click", True, Theme.TEXT_MUTED)
        screen.blit(s_key, s_key.get_rect(centerx=shape_card.centerx, y=shape_card.bottom - 35))

        # Color Card
        c_hover = color_card.collidepoint(mouse_pos)
        c_bg = Theme.CARD_HOVER if c_hover else Theme.CARD_BG
        c_border = Theme.GOLD if c_hover else Theme.CARD_BORDER
        pygame.draw.rect(screen, c_bg, color_card, border_radius=20)
        pygame.draw.rect(screen, c_border, color_card, 3 if c_hover else 2, border_radius=20)

        preview_data = [("Red", (220, 60, 60)), ("Green", (60, 180, 75)),
                        ("Blue", (70, 130, 230)), ("Yellow", (255, 220, 50))]
        for i, (_, pcol) in enumerate(preview_data):
            cx = color_card.x + 55 + i * 80
            sw = pygame.Rect(cx - 20, color_card.y + 95, 40, 40)
            pygame.draw.rect(screen, pcol, sw, border_radius=8)
            pygame.draw.rect(screen, (255, 255, 255), sw, 2, border_radius=8)

        c_title = fonts["title"].render("Color Match", True, (255, 180, 100))
        screen.blit(c_title, c_title.get_rect(centerx=color_card.centerx, y=color_card.y + 200))
        c_desc1 = fonts["body"].render("Identify colors with", True, Theme.TEXT_SECONDARY)
        c_desc2 = fonts["body"].render("camera recognition", True, Theme.TEXT_SECONDARY)
        screen.blit(c_desc1, c_desc1.get_rect(centerx=color_card.centerx, y=color_card.y + 260))
        screen.blit(c_desc2, c_desc2.get_rect(centerx=color_card.centerx, y=color_card.y + 288))
        c_key = fonts["small"].render("Press 2 or Click", True, Theme.TEXT_MUTED)
        screen.blit(c_key, c_key.get_rect(centerx=color_card.centerx, y=color_card.bottom - 35))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    return selected


# ===============================================================
# ENTRY POINT
# ===============================================================

def run(child_id: str = "unknown") -> dict:
    """Entry point for the shape/color matching module.

    Shows a mode selection screen, then launches the chosen game.

    Args:
        child_id: ID of the child playing

    Returns:
        Dictionary of game metrics
    """
    mode = _show_mode_select()

    if mode == "color":
        game = ColorGame(child_id)
    else:
        game = ShapeGame(child_id)

    return game.run_game()


if __name__ == "__main__":
    metrics = run("test_child")
    print(f"\n[Game] Final metrics: {metrics}")

