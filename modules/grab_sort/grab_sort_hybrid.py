"""
Grab & Sort Game Module — Hybrid Version
=========================================
Works with OR without camera/hand tracking.
Automatically detects available input methods.

Usage:
    from modules.grab_sort.grab_sort_hybrid import run
    metrics = run(child_id="child_001")
"""

import pygame
import sys
import math
import time
import random
from typing import Optional, Dict, List, Tuple

# Try to import camera/hand tracking
try:
    import cv2
    import numpy as np
    from cvzone.HandTrackingModule import HandDetector
    CAMERA_AVAILABLE = True
except ImportError:
    CAMERA_AVAILABLE = False

# Try to import TTS
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False


# ─── THEME & CONSTANTS ────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 30

    BG_TOP = (30, 50, 80)
    BG_BOT = (50, 80, 120)

    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 200, 230)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (40, 60, 95)

    HAND_COLOR = (100, 200, 255)
    PINCH_THRESHOLD = 60


# ─── CHALLENGES & DATA ────────────────────────────────────
CHALLENGES = [
    {
        "instruction": "Sort by COLOUR",
        "attribute": "color",
        "trays": [
            {"label": "Red", "match": "red", "bg": (60, 60, 200)},
            {"label": "Blue", "match": "blue", "bg": (200, 60, 60)},
            {"label": "Green", "match": "green", "bg": (60, 180, 60)},
        ],
    },
    {
        "instruction": "Sort by SHAPE",
        "attribute": "shape",
        "trays": [
            {"label": "Circle", "match": "circle", "bg": (160, 100, 200)},
            {"label": "Square", "match": "square", "bg": (200, 160, 60)},
            {"label": "Triangle", "match": "triangle", "bg": (60, 180, 200)},
        ],
    },
    {
        "instruction": "Sort by SIZE",
        "attribute": "size",
        "trays": [
            {"label": "Small", "match": "small", "bg": (200, 120, 60)},
            {"label": "Medium", "match": "medium", "bg": (60, 120, 200)},
            {"label": "Large", "match": "large", "bg": (60, 200, 160)},
        ],
    },
]

ITEM_POOL = [
    {"label": "Red Circle S", "color": "red", "shape": "circle", "size": "small", "draw_color": (60, 60, 200)},
    {"label": "Blue Square M", "color": "blue", "shape": "square", "size": "medium", "draw_color": (200, 60, 60)},
    {"label": "Green Triangle L", "color": "green", "shape": "triangle", "size": "large", "draw_color": (60, 180, 60)},
    {"label": "Red Square L", "color": "red", "shape": "square", "size": "large", "draw_color": (60, 60, 200)},
    {"label": "Blue Circle S", "color": "blue", "shape": "circle", "size": "small", "draw_color": (200, 60, 60)},
    {"label": "Green Square M", "color": "green", "shape": "square", "size": "medium", "draw_color": (60, 180, 60)},
]


# ─── SORTABLE OBJECT CLASS ────────────────────────────────
class SortableObject:
    """Draggable object with category."""

    def __init__(self, name: str, category: str, color: Tuple[int, int, int], position: Tuple[int, int], item: dict):
        self.name = name
        self.category = category
        self.color = color
        self.spawn_pos = position
        self.position = list(position)
        self.rect = pygame.Rect(position[0] - 60, position[1] - 40, 120, 80)
        self.dragging = False
        self.correctly_placed = False
        self.hover = False
        self.item = item

    def update_position(self, pos: Tuple[int, int]) -> None:
        self.position = list(pos)
        self.rect.center = pos

    def check_collision(self, bin_rect: pygame.Rect) -> bool:
        return self.rect.colliderect(bin_rect)

    def check_hover(self, cursor_pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(cursor_pos)

    def reset_position(self) -> None:
        self.position = list(self.spawn_pos)
        self.rect.center = self.spawn_pos

    def draw(self, surface: pygame.Surface, fonts: dict):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=12)
        border_width = 4 if self.hover or self.dragging else 2
        pygame.draw.rect(surface, (255, 255, 255), self.rect, border_width, border_radius=12)
        
        text_surf = fonts["body"].render(self.name, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


# ─── CATEGORY BIN CLASS ───────────────────────────────────
class CategoryBin:
    """Target bin for sorting."""

    def __init__(self, category: str, rect: pygame.Rect, color: Tuple[int, int, int]):
        self.category = category
        self.rect = rect
        self.color = color
        self.flash_timer = 0.0
        self.flash_color = None

    def accepts(self, obj: SortableObject) -> bool:
        return obj.category == self.category

    def animate_feedback(self, correct: bool) -> None:
        self.flash_timer = 0.5
        self.flash_color = Theme.SUCCESS if correct else Theme.DANGER

    def update(self, dt: float):
        if self.flash_timer > 0:
            self.flash_timer = max(0, self.flash_timer - dt)

    def draw(self, surface: pygame.Surface, fonts: dict):
        draw_rect = self.rect.copy()
        
        if self.flash_timer > 0 and self.flash_color:
            alpha = self.flash_timer / 0.5
            color = tuple(
                int(self.color[i] * (1 - alpha) + self.flash_color[i] * alpha)
                for i in range(3)
            )
        else:
            color = self.color

        pygame.draw.rect(surface, color, draw_rect, border_radius=16)
        pygame.draw.rect(surface, (200, 200, 200), draw_rect, 3, border_radius=16)

        text_surf = fonts["subtitle"].render(self.category, True, Theme.TEXT_PRIMARY)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        surface.blit(text_surf, text_rect)


# ─── MAIN GAME ─────────────────────────────────────────────
class GrabSortHybrid:
    """Hybrid Grab & Sort - works with mouse OR hand tracking."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_FEEDBACK = "feedback"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Try to initialize camera
        self.camera_mode = False
        if CAMERA_AVAILABLE:
            try:
                self.camera = cv2.VideoCapture(0)
                if self.camera.isOpened():
                    self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                    self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                    self.detector = HandDetector(detectionCon=0.8, maxHands=1)
                    self.camera_mode = True
                    print("[GrabSort] Camera mode enabled")
                else:
                    self.camera = None
                    print("[GrabSort] Camera not available - using mouse mode")
            except Exception as e:
                self.camera = None
                self.camera_mode = False
                print(f"[GrabSort] Camera init failed - using mouse mode: {e}")
        else:
            self.camera = None
            print("[GrabSort] Camera libraries not available - using mouse mode")

        # TTS
        self.tts = None
        if TTS_AVAILABLE:
            try:
                self.tts = pyttsx3.init()
                self.tts.setProperty("rate", 145)
            except:
                pass

        # Game data
        self.round_number = 0
        self.objects: List[SortableObject] = []
        self.bins: List[CategoryBin] = []
        self.dragged_object: Optional[SortableObject] = None

        # Stats
        self.objects_sorted = 0
        self.correct = 0
        self.wrong_bins = 0
        self.round_times: List[float] = []
        self.round_start_time = 0.0
        self.start_time = 0.0

        # UI
        self.feedback_timer = 0.0
        self.ready_timer = 2.0

        # Hand tracking state
        self.hand_cursor = None
        self.is_pinching = False

    def _speak(self, text: str):
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except:
                pass

    def _init_pygame(self):
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        title = "🎯 Grab & Sort (Camera Mode)" if self.camera_mode else "🎯 Grab & Sort (Mouse Mode)"
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()

        family = "Arial"
        self.fonts = {
            "title": pygame.font.SysFont(family, 48, bold=True),
            "subtitle": pygame.font.SysFont(family, 28),
            "body": pygame.font.SysFont(family, 22),
            "small": pygame.font.SysFont(family, 18),
            "hud": pygame.font.SysFont(family, 24),
            "huge": pygame.font.SysFont(family, 64, bold=True),
        }

    def setup_round(self) -> None:
        self.round_number += 1
        
        challenge = random.choice(CHALLENGES)
        attribute = challenge["attribute"]
        
        # Create bins
        bin_categories = challenge["trays"]
        num_bins = len(bin_categories)
        bin_width = 200
        bin_height = 120
        bin_spacing = (Theme.WIDTH - num_bins * bin_width) // (num_bins + 1)
        
        self.bins = []
        for i, tray_cfg in enumerate(bin_categories):
            x = bin_spacing + i * (bin_width + bin_spacing)
            y = Theme.HEIGHT - 180
            rect = pygame.Rect(x, y, bin_width, bin_height)
            color = tray_cfg["bg"]
            self.bins.append(CategoryBin(tray_cfg["match"], rect, color))

        # Create objects
        items = random.choices(ITEM_POOL, k=3)
        self.objects = []
        obj_spacing = Theme.WIDTH // 4
        for i, item in enumerate(items):
            x = obj_spacing + i * obj_spacing
            y = 120
            obj = SortableObject(item["label"], item[attribute], item["draw_color"], (x, y), item)
            self.objects.append(obj)

        self.round_start_time = time.time()
        self._speak(challenge["instruction"])

    def _process_hand_tracking(self):
        if not self.camera_mode or not self.camera:
            return

        ret, frame = self.camera.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        hands, frame = self.detector.findHands(frame, flipType=False)

        if hands:
            hand = hands[0]
            lmList = hand['lmList']
            index_tip = lmList[8][:2]
            
            game_x = int(index_tip[0] * Theme.WIDTH / 1280)
            game_y = int(index_tip[1] * Theme.HEIGHT / 720)
            self.hand_cursor = (game_x, game_y)

            length, _, _ = self.detector.findDistance(lmList[8], lmList[12], frame, draw=False)
            self.is_pinching = length < Theme.PINCH_THRESHOLD
        else:
            self.hand_cursor = None
            self.is_pinching = False

        cv2.imshow("Hand Tracking", frame)

    def run(self) -> dict:
        self._init_pygame()
        self.setup_round()
        self.start_time = time.time()

        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0

            # Events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                elif not self.camera_mode:  # Mouse events only if not in camera mode
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        pos = pygame.mouse.get_pos()
                        for obj in self.objects:
                            if not obj.correctly_placed and obj.check_hover(pos):
                                obj.dragging = True
                                self.dragged_object = obj
                                break
                    elif event.type == pygame.MOUSEBUTTONUP:
                        if self.dragged_object:
                            self._check_drop(self.dragged_object)
                            self.dragged_object.dragging = False
                            self.dragged_object = None

            # Camera mode input
            if self.camera_mode:
                self._process_hand_tracking()
                if cv2.waitKey(1) == 27:
                    self.running = False

            # Mouse mode input
            if not self.camera_mode and self.dragged_object:
                self.dragged_object.update_position(pygame.mouse.get_pos())

            # Update bins
            for bin in self.bins:
                bin.update(dt)

            # Update hover states
            cursor_pos = self.hand_cursor if self.camera_mode else pygame.mouse.get_pos()
            for obj in self.objects:
                if not obj.correctly_placed and not obj.dragging:
                    obj.hover = obj.check_hover(cursor_pos)

            # Draw
            self._draw_background()
            self._draw_hud()

            for bin in self.bins:
                bin.draw(self.screen, self.fonts)

            for obj in self.objects:
                if not obj.correctly_placed:
                    obj.draw(self.screen, self.fonts)

            pygame.display.flip()

            # Check round complete
            if all(o.correctly_placed for o in self.objects):
                if self.round_number >= 3:
                    break
                else:
                    time.sleep(1)
                    self.setup_round()

        # Cleanup
        if self.camera:
            self.camera.release()
            cv2.destroyAllWindows()
        pygame.quit()

        accuracy = (self.correct / max(1, self.objects_sorted) * 100) if self.objects_sorted > 0 else 0
        return {
            "objects_sorted": self.objects_sorted,
            "correct": self.correct,
            "wrong_bins": self.wrong_bins,
            "accuracy": round(accuracy, 1),
            "rounds_completed": self.round_number,
            "mode": "camera" if self.camera_mode else "mouse"
        }

    def _check_drop(self, obj: SortableObject):
        for bin in self.bins:
            if obj.check_collision(bin.rect):
                self.objects_sorted += 1
                if bin.accepts(obj):
                    obj.correctly_placed = True
                    bin.animate_feedback(True)
                    self.correct += 1
                    self._speak("Well done!")
                else:
                    obj.reset_position()
                    bin.animate_feedback(False)
                    self.wrong_bins += 1
                    self._speak("Try again!")
                return

    def _draw_background(self):
        for y in range(Theme.HEIGHT):
            t = y / Theme.HEIGHT
            color = tuple(
                int(Theme.BG_TOP[i] * (1 - t) + Theme.BG_BOT[i] * t)
                for i in range(3)
            )
            pygame.draw.line(self.screen, color, (0, y), (Theme.WIDTH, y))

    def _draw_hud(self):
        hud_rect = pygame.Rect(0, 0, Theme.WIDTH, 60)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud_rect)

        round_text = f"Round {self.round_number}/3"
        round_surf = self.fonts["hud"].render(round_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(round_surf, (20, 18))

        score_text = f"Correct: {self.correct}/{self.objects_sorted}"
        score_surf = self.fonts["hud"].render(score_text, True, Theme.SUCCESS)
        score_rect = score_surf.get_rect(center=(Theme.WIDTH // 2, 30))
        self.screen.blit(score_surf, score_rect)


def run(child_id: str = "") -> dict:
    """Entry point for hybrid Grab & Sort module."""
    game = GrabSortHybrid(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print("\n=== Grab & Sort Results ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
