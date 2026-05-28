"""
Memory Game Module — Growing Grid Card-Flip Game
===================================================
Classic card-matching game with adaptive difficulty.
Grid grows from 2×2 → 3×2 → 4×2 → 3×3 → 4×3 as child succeeds.

Usage:
    from modules.memory_game.memory_game import run
    metrics = run(child_id="child_001")
"""

import pygame
import sys
import os
import json
import math
import time
import random
from typing import Optional, Dict, List, Tuple

# Path to external JSON data
DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "assets", "data"
)

# Path to image assets
IMAGES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "assets", "images"
)


def _load_card_faces_from_json():
    """Load card faces from JSON file, falling back to hardcoded CARD_FACES."""
    filepath = os.path.join(DATA_DIR, "memory_cards.json")
    try:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data and len(data) > 0:
                return [(d["emoji"], d["name"], tuple(d["color"])) for d in data]
    except (json.JSONDecodeError, KeyError, FileNotFoundError) as e:
        print(f"[Memory] Warning: Could not load JSON data: {e}")
    return list(CARD_FACES)

# ─── CARD DATA (name + color) ─────────────────────
CARD_FACES = [
    ("Cat",      "Cat",      (255, 160, 100)),
    ("Dog",      "Dog",      (180, 130, 90)),
    ("Frog",     "Frog",     (100, 200, 120)),
    ("Lion",     "Lion",     (240, 180, 60)),
    ("Penguin",  "Penguin",  (80, 80, 80)),
    ("Butterfly","Butterfly",(180, 100, 220)),
    ("Flower",   "Flower",   (255, 220, 50)),
    ("Apple",    "Apple",    (220, 60, 60)),
    ("Banana",   "Banana",   (255, 230, 80)),
    ("Star",     "Star",     (255, 210, 70)),
    ("Balloon",  "Balloon",  (230, 80, 80)),
    ("Car",      "Car",      (60, 140, 230)),
    ("House",    "House",    (200, 140, 80)),
    ("Rainbow",  "Rainbow",  (200, 100, 255)),
    ("Music",    "Music",    (100, 200, 255)),
    ("Pizza",    "Pizza",    (255, 180, 60)),
    ("Ball",     "Ball",     (240, 240, 240)),
    ("Bee",      "Bee",      (255, 220, 50)),
    ("Moon",     "Moon",     (200, 200, 160)),
    ("Heart",    "Heart",    (230, 50, 80)),
]

# Grid level progression: (rows, cols, num_pairs)
LEVELS = [
    (2, 2, 2),    # Level 1: 4 cards, 2 pairs
    (2, 3, 3),    # Level 2: 6 cards, 3 pairs
    (2, 4, 4),    # Level 3: 8 cards, 4 pairs
    (3, 3, 4),    # Level 4: 9 cards → use 8 (4 pairs) + 1 dummy
    (3, 4, 6),    # Level 5: 12 cards, 6 pairs
    (4, 4, 8),    # Level 6: 16 cards, 8 pairs
]


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 60

    # Backgrounds
    BG_TOP = (25, 30, 55)
    BG_BOT = (45, 55, 90)

    # Cards
    CARD_BACK = (70, 80, 130)
    CARD_BACK_BORDER = (100, 115, 170)
    CARD_FACE_BG = (240, 245, 255)
    CARD_MATCHED = (80, 200, 130)
    CARD_WRONG = (230, 80, 80)
    CARD_RADIUS = 14

    # UI
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 190, 220)
    TEXT_MUTED = (120, 130, 160)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (35, 42, 70)

    # Fonts
    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


# ─── CARD CLASS ───────────────────────────────────────────
class Card:
    """A single memory card with flip animation."""

    def __init__(self, face_id: int, rect: pygame.Rect):
        self.face_id = face_id
        self.rect = rect
        self.is_flipped = False
        self.is_matched = False
        self.flip_progress = 0.0   # 0 = face-down, 1 = face-up
        self.flip_speed = 4.0
        self.flip_target = 0.0
        self.wrong_flash = 0.0     # countdown for red flash

    def flip_up(self):
        self.flip_target = 1.0

    def flip_down(self):
        self.flip_target = 0.0

    def update(self, dt: float):
        # Animate flip
        if self.flip_progress < self.flip_target:
            self.flip_progress = min(self.flip_progress + dt * self.flip_speed, 1.0)
        elif self.flip_progress > self.flip_target:
            self.flip_progress = max(self.flip_progress - dt * self.flip_speed, 0.0)

        self.is_flipped = self.flip_progress > 0.5

        # Wrong flash decay
        if self.wrong_flash > 0:
            self.wrong_flash = max(0, self.wrong_flash - dt * 2)

    def draw(self, surface: pygame.Surface, fonts: dict):
        """Draw the card with flip animation."""
        # Flip effect: shrink width at midpoint
        progress = self.flip_progress
        scale = abs(math.cos(progress * math.pi))
        if scale < 0.05:
            scale = 0.05

        w = int(self.rect.width * scale)
        h = self.rect.height
        x = self.rect.centerx - w // 2
        y = self.rect.y

        draw_rect = pygame.Rect(x, y, w, h)

        if self.is_matched:
            # Matched cards: green tint
            bg_color = Theme.CARD_MATCHED
            border_color = (120, 240, 170)
        elif self.wrong_flash > 0:
            # Wrong flash: red
            t = self.wrong_flash
            bg_color = (
                int(Theme.CARD_BACK[0] * (1 - t) + Theme.CARD_WRONG[0] * t),
                int(Theme.CARD_BACK[1] * (1 - t) + Theme.CARD_WRONG[1] * t),
                int(Theme.CARD_BACK[2] * (1 - t) + Theme.CARD_WRONG[2] * t),
            )
            border_color = Theme.CARD_WRONG
        elif self.is_flipped:
            bg_color = Theme.CARD_FACE_BG
            border_color = CARD_FACES[self.face_id][2]
        else:
            bg_color = Theme.CARD_BACK
            border_color = Theme.CARD_BACK_BORDER

        # Draw card body
        pygame.draw.rect(surface, bg_color, draw_rect, border_radius=Theme.CARD_RADIUS)
        pygame.draw.rect(surface, border_color, draw_rect, 3, border_radius=Theme.CARD_RADIUS)

        if self.is_flipped or self.is_matched:
            # Show face content
            _, name, color = CARD_FACES[self.face_id]

            # Try to show image from the shared image cache
            img = _card_image_cache.get(name.lower())
            if img and w > 30:
                img_rect = img.get_rect(center=(draw_rect.centerx, draw_rect.centery - 10))
                surface.blit(img, img_rect)
            elif w > 30:
                # Fallback: draw the first letter large
                letter_surf = fonts["emoji"].render(name[0], True, color)
                letter_rect = letter_surf.get_rect(center=(draw_rect.centerx, draw_rect.centery - 10))
                surface.blit(letter_surf, letter_rect)

            # Name (small, below image)
            if w > 50:
                name_surf = fonts["small"].render(name, True, (80, 80, 80) if not self.is_matched else Theme.TEXT_PRIMARY)
                name_rect = name_surf.get_rect(center=(draw_rect.centerx, draw_rect.centery + 30))
                surface.blit(name_surf, name_rect)
        else:
            # Draw card back pattern (question mark)
            if w > 20:
                q_surf = fonts["emoji"].render("?", True, Theme.CARD_BACK_BORDER)
                q_rect = q_surf.get_rect(center=draw_rect.center)
                surface.blit(q_surf, q_rect)


# Module-level image cache for card faces
_card_image_cache = {}


# ─── MAIN GAME ─────────────────────────────────────────────
class MemoryGame:
    """Growing Grid Memory Game."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_CHECKING = "checking"
    STATE_LEVEL_UP = "level_up"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Game data
        self.level = 0
        self.cards: List[Card] = []
        self.first_pick: Optional[int] = None
        self.second_pick: Optional[int] = None
        self.check_timer = 0.0
        self.level_up_timer = 0.0

        # Stats
        self.total_flips = 0
        self.total_pairs = 0
        self.total_wrong = 0
        self.levels_completed = 0
        self.start_time = 0.0
        self.score = 0

        # Hover
        self.hovered_card = -1
        self.hovered_undo = False

        # Undo history
        self.history = []
        self.undo_btn_rect = pygame.Rect(740, 10, 110, 35)

        # CV-based hand tracking
        self.cv_detector = None
        self.cv_available = False
        self._cv_select_cooldown = 0.0

    def _init_pygame(self):
        pygame.init()
        global _card_image_cache
        _card_image_cache.clear()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("🧠 Memory Game")
        self.clock = pygame.time.Clock()

        # Fonts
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
            "title": pygame.font.SysFont(family, 48, bold=True),
            "subtitle": pygame.font.SysFont(family, 28),
            "body": pygame.font.SysFont(family, 22),
            "small": pygame.font.SysFont(family, 16),
            "emoji": pygame.font.SysFont(family, 40),
            "hud": pygame.font.SysFont(family, 24),
            "huge": pygame.font.SysFont(family, 64, bold=True),
            "button": pygame.font.SysFont(family, 26, bold=True),
        }

        # Load images for card faces
        if not _card_image_cache:
            search_dirs = [IMAGES_DIR]
            try:
                for item in os.listdir(IMAGES_DIR):
                    item_path = os.path.join(IMAGES_DIR, item)
                    if os.path.isdir(item_path):
                        search_dirs.append(item_path)
            except OSError:
                pass

            for search_dir in search_dirs:
                try:
                    for filename in os.listdir(search_dir):
                        if filename.lower().endswith(".png"):
                            name = os.path.splitext(filename)[0].lower()
                            filepath = os.path.join(search_dir, filename)
                            try:
                                img = pygame.image.load(filepath).convert_alpha()
                                _card_image_cache[name] = pygame.transform.smoothscale(img, (55, 55))
                            except Exception:
                                pass
                except OSError:
                    pass
            print(f"[Memory] Loaded {len(_card_image_cache)} card images")

        # Initialize CV hand tracking
        self._init_cv_detector()

    def _init_cv_detector(self):
        """Initialize the CV hand tracking answer detector."""
        try:
            from core.cv_answer_detector import CVAnswerDetector
            self.cv_detector = CVAnswerDetector(
                game_width=Theme.WIDTH,
                game_height=Theme.HEIGHT,
                show_camera_window=True,
                camera_window_name="Memory Game - Hand Tracking",
            )
            self.cv_available = self.cv_detector.start()
            if self.cv_available:
                print("[Memory] CV hand tracking enabled \u2014 point and pinch to flip cards!")
            else:
                print("[Memory] CV not available, using mouse/click mode")
        except ImportError:
            print("[Memory] CVAnswerDetector not found, using mouse/click mode")
            self.cv_available = False

    def _stop_cv_detector(self):
        """Stop the CV detector and release camera."""
        if self.cv_detector is not None:
            self.cv_detector.stop()
            self.cv_detector = None
            self.cv_available = False

    def _setup_level(self):
        """Create cards for the current level."""
        if self.level >= len(LEVELS):
            self.state = self.STATE_GAME_OVER
            return

        rows, cols, num_pairs = LEVELS[self.level]
        total_cells = rows * cols

        # Select random card faces (from JSON or hardcoded fallback)
        available_faces = _load_card_faces_from_json()
        faces = random.sample(range(len(available_faces)), num_pairs)

        # Create pairs
        card_ids = faces * 2  # Each face appears twice

        # If grid has odd cells, pad with a unique dummy face (matched from start)
        dummy_faces = []
        if len(card_ids) < total_cells:
            unused_faces = [f for f in range(len(available_faces)) if f not in faces]
            num_needed = total_cells - len(card_ids)
            if len(unused_faces) >= num_needed:
                dummy_faces = random.sample(unused_faces, num_needed)
            else:
                dummy_faces = unused_faces + [faces[0]] * (num_needed - len(unused_faces))
            card_ids.extend(dummy_faces)

        random.shuffle(card_ids)

        # Calculate card rectangles
        grid_width = min(800, Theme.WIDTH - 100)
        grid_height = min(500, Theme.HEIGHT - 220)
        card_w = (grid_width - (cols + 1) * 12) // cols
        card_h = (grid_height - (rows + 1) * 12) // rows
        card_w = min(card_w, 160)
        card_h = min(card_h, 160)

        total_grid_w = cols * card_w + (cols - 1) * 12
        total_grid_h = rows * card_h + (rows - 1) * 12
        start_x = (Theme.WIDTH - total_grid_w) // 2
        start_y = 160 + (grid_height - total_grid_h) // 2

        self.cards = []
        for i, face_id in enumerate(card_ids):
            r = i // cols
            c = i % cols
            x = start_x + c * (card_w + 12)
            y = start_y + r * (card_h + 12)
            card = Card(face_id, pygame.Rect(x, y, card_w, card_h))

            # Handle odd-cell dummy (mark as matched)
            if face_id in dummy_faces:
                card.is_matched = True
                card.flip_progress = 1.0
                card.flip_target = 1.0

            self.cards.append(card)

        self.first_pick = None
        self.second_pick = None
        self.hovered_card = -1
        self.history = []

    def _save_state(self):
        """Save a snapshot of the game state to history."""
        snapshot = {
            "cards": [(c.is_flipped, c.is_matched, c.flip_progress, c.flip_target, c.wrong_flash) for c in self.cards],
            "first_pick": self.first_pick,
            "second_pick": self.second_pick,
            "state": self.state,
            "score": self.score,
            "total_flips": self.total_flips,
            "total_pairs": self.total_pairs,
            "total_wrong": self.total_wrong
        }
        self.history.append(snapshot)

    def _undo(self):
        """Revert to the last saved game state snapshot."""
        if not self.history:
            return
        snapshot = self.history.pop()
        for i, card_snap in enumerate(snapshot["cards"]):
            c = self.cards[i]
            c.is_flipped, c.is_matched, c.flip_progress, c.flip_target, c.wrong_flash = card_snap
        self.first_pick = snapshot["first_pick"]
        self.second_pick = snapshot["second_pick"]
        self.state = snapshot["state"]
        self.score = snapshot["score"]
        self.total_flips = snapshot["total_flips"]
        self.total_pairs = snapshot["total_pairs"]
        self.total_wrong = snapshot["total_wrong"]
        self.check_timer = 0.0

    def _handle_click(self, pos: Tuple[int, int]):
        """Handle a card click."""
        if self.state == self.STATE_READY:
            self.state = self.STATE_PLAYING
            self.start_time = time.time()
            self._setup_level()
            return

        if self.state == self.STATE_GAME_OVER:
            self.running = False
            return

        if self.state == self.STATE_LEVEL_UP:
            return

        if self.state != self.STATE_PLAYING:
            return

        # Find clicked card
        for i, card in enumerate(self.cards):
            if card.rect.collidepoint(pos) and not card.is_matched and not card.is_flipped:
                if self.first_pick is None:
                    self._save_state()
                    self.first_pick = i
                    card.flip_up()
                    self.total_flips += 1
                elif self.second_pick is None and i != self.first_pick:
                    self._save_state()
                    self.second_pick = i
                    card.flip_up()
                    self.total_flips += 1
                    # Start check timer
                    self.state = self.STATE_CHECKING
                    self.check_timer = time.time()
                break

    def _update(self, dt: float):
        """Update game state."""
        # Update card animations
        for card in self.cards:
            card.update(dt)

        if self.state == self.STATE_CHECKING:
            elapsed = time.time() - self.check_timer
            if elapsed > 0.8:
                # Check if pair matches
                card_a = self.cards[self.first_pick]
                card_b = self.cards[self.second_pick]

                if card_a.face_id == card_b.face_id:
                    # Match!
                    card_a.is_matched = True
                    card_b.is_matched = True
                    self.total_pairs += 1
                    self.score += 20 + max(0, 10 - self.total_wrong)  # Bonus for fewer mistakes
                else:
                    # No match
                    card_a.flip_down()
                    card_b.flip_down()
                    card_a.wrong_flash = 1.0
                    card_b.wrong_flash = 1.0
                    self.total_wrong += 1

                self.first_pick = None
                self.second_pick = None
                self.state = self.STATE_PLAYING

                # Check if level complete
                unmatched = [c for c in self.cards if not c.is_matched]
                if len(unmatched) == 0:
                    self.levels_completed += 1
                    self.level += 1
                    if self.level >= len(LEVELS):
                        self.state = self.STATE_GAME_OVER
                    else:
                        self.state = self.STATE_LEVEL_UP
                        self.level_up_timer = time.time()

        elif self.state == self.STATE_LEVEL_UP:
            if time.time() - self.level_up_timer > 2.0:
                self._setup_level()
                self.state = self.STATE_PLAYING

    def _draw_background(self):
        if not hasattr(self, '_bg_cache'):
            self._bg_cache = pygame.Surface((Theme.WIDTH, Theme.HEIGHT))
            for y in range(Theme.HEIGHT):
                t = y / Theme.HEIGHT
                r = int(Theme.BG_TOP[0] * (1 - t) + Theme.BG_BOT[0] * t)
                g = int(Theme.BG_TOP[1] * (1 - t) + Theme.BG_BOT[1] * t)
                b = int(Theme.BG_TOP[2] * (1 - t) + Theme.BG_BOT[2] * t)
                pygame.draw.line(self._bg_cache, (r, g, b), (0, y), (Theme.WIDTH, y))
        self.screen.blit(self._bg_cache, (0, 0))

    def _draw_hud(self):
        """Draw HUD bar."""
        hud_rect = pygame.Rect(0, 0, Theme.WIDTH, 55)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud_rect)
        pygame.draw.line(self.screen, Theme.CARD_BACK_BORDER, (0, 55), (Theme.WIDTH, 55), 2)

        # Score
        score_text = self.fonts["hud"].render(f"⭐ Score: {self.score}", True, Theme.GOLD)
        self.screen.blit(score_text, (20, 14))

        # Level
        level_text = self.fonts["hud"].render(f"Level {self.level + 1}/{len(LEVELS)}", True, Theme.TEXT_PRIMARY)
        level_rect = level_text.get_rect(center=(Theme.WIDTH // 2, 28))
        self.screen.blit(level_text, level_rect)

        # Flips
        flips_text = self.fonts["hud"].render(f"Flips: {self.total_flips}", True, Theme.TEXT_SECONDARY)
        flips_rect = flips_text.get_rect(right=Theme.WIDTH - 20, centery=28)
        self.screen.blit(flips_text, flips_rect)

        # Draw Undo Button in HUD
        if self.state in (self.STATE_PLAYING, self.STATE_CHECKING):
            has_history = len(self.history) > 0
            if has_history:
                btn_bg = (90, 110, 160) if self.hovered_undo else Theme.CARD_BACK
                btn_border = Theme.GOLD if self.hovered_undo else Theme.CARD_BACK_BORDER
                text_color = Theme.TEXT_PRIMARY
            else:
                btn_bg = (40, 48, 75)
                btn_border = (60, 70, 100)
                text_color = Theme.TEXT_MUTED

            pygame.draw.rect(self.screen, btn_bg, self.undo_btn_rect, border_radius=8)
            pygame.draw.rect(self.screen, btn_border, self.undo_btn_rect, 2, border_radius=8)
            
            try:
                undo_text = self.fonts["hud"].render("↩ Undo", True, text_color)
            except Exception:
                undo_text = self.fonts["hud"].render("Undo", True, text_color)
            
            undo_rect = undo_text.get_rect(center=self.undo_btn_rect.center)
            self.screen.blit(undo_text, undo_rect)

        # Level info bar
        if self.level < len(LEVELS):
            rows, cols, pairs = LEVELS[self.level]
            info = self.fonts["small"].render(
                f"Grid: {rows}×{cols}  •  {pairs} pairs to find", True, Theme.TEXT_MUTED
            )
            info_rect = info.get_rect(center=(Theme.WIDTH // 2, 75))
            self.screen.blit(info, info_rect)

    def _draw_ready_screen(self):
        """Draw the start screen."""
        bounce = math.sin(time.time() * 2) * 8
        title = self.fonts["title"].render("🧠 Memory Game", True, Theme.TEXT_PRIMARY)
        title_rect = title.get_rect(center=(Theme.WIDTH // 2, 250 + bounce))
        self.screen.blit(title, title_rect)

        desc = self.fonts["subtitle"].render("Find matching pairs! Grid grows as you level up.", True, Theme.TEXT_SECONDARY)
        desc_rect = desc.get_rect(center=(Theme.WIDTH // 2, 330))
        self.screen.blit(desc, desc_rect)

        # Pulsing start hint
        alpha = int(180 + 75 * math.sin(time.time() * 3))
        hint_color = (alpha, alpha, min(255, alpha + 40))
        hint = self.fonts["body"].render("Click anywhere to start!", True, hint_color)
        hint_rect = hint.get_rect(center=(Theme.WIDTH // 2, 430))
        self.screen.blit(hint, hint_rect)

        # Controls
        controls = self.fonts["small"].render("ESC = Quit", True, Theme.TEXT_MUTED)
        self.screen.blit(controls, controls.get_rect(center=(Theme.WIDTH // 2, 520)))

    def _draw_level_up(self):
        """Draw level-up celebration."""
        # Dark overlay
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))

        bounce = math.sin(time.time() * 4) * 10
        text = self.fonts["huge"].render("⭐ Level Up! ⭐", True, Theme.GOLD)
        text_rect = text.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2 - 20 + bounce))
        self.screen.blit(text, text_rect)

        next_level = self.level
        if next_level < len(LEVELS):
            rows, cols, pairs = LEVELS[next_level]
            info = self.fonts["subtitle"].render(
                f"Next: {rows}×{cols} grid — {pairs} pairs", True, Theme.TEXT_SECONDARY
            )
            info_rect = info.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2 + 50))
            self.screen.blit(info, info_rect)

    def _draw_game_over(self):
        """Draw game over screen."""
        duration = time.time() - self.start_time if self.start_time else 0
        minutes = int(duration) // 60
        seconds = int(duration) % 60

        # Title
        bounce = math.sin(time.time() * 2) * 5
        title = self.fonts["huge"].render("🎉 Amazing! 🎉", True, Theme.GOLD)
        title_rect = title.get_rect(center=(Theme.WIDTH // 2, 150 + bounce))
        self.screen.blit(title, title_rect)

        # Stars based on performance
        accuracy = (self.total_pairs * 2) / max(1, self.total_flips)
        if accuracy > 0.7:
            stars = "⭐⭐⭐"
        elif accuracy > 0.4:
            stars = "⭐⭐"
        else:
            stars = "⭐"

        star_surf = self.fonts["huge"].render(stars, True, Theme.GOLD)
        star_rect = star_surf.get_rect(center=(Theme.WIDTH // 2, 240))
        self.screen.blit(star_surf, star_rect)

        # Stats box
        box_w, box_h = 400, 220
        box_x = (Theme.WIDTH - box_w) // 2
        box_y = 300
        pygame.draw.rect(self.screen, Theme.HUD_BG, (box_x, box_y, box_w, box_h), border_radius=16)
        pygame.draw.rect(self.screen, Theme.CARD_BACK_BORDER, (box_x, box_y, box_w, box_h), 2, border_radius=16)

        stats = [
            (f"Score: {self.score}", Theme.GOLD),
            (f"Pairs Found: {self.total_pairs}", Theme.SUCCESS),
            (f"Total Flips: {self.total_flips}", Theme.TEXT_SECONDARY),
            (f"Levels Cleared: {self.levels_completed}/{len(LEVELS)}", Theme.TEXT_SECONDARY),
            (f"Time: {minutes}m {seconds}s", Theme.TEXT_SECONDARY),
        ]

        for i, (text, color) in enumerate(stats):
            stat_surf = self.fonts["body"].render(text, True, color)
            stat_rect = stat_surf.get_rect(center=(Theme.WIDTH // 2, box_y + 35 + i * 38))
            self.screen.blit(stat_surf, stat_rect)

        # Exit hint
        hint = self.fonts["body"].render("Click anywhere to finish", True, Theme.TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(center=(Theme.WIDTH // 2, 570)))

    def _process_cv_input(self, dt: float):
        """Process CV hand tracking input for card flipping and undo."""
        if not self.cv_available or self.cv_detector is None:
            return

        self.cv_detector.update()

        # Update cooldown
        if self._cv_select_cooldown > 0:
            self._cv_select_cooldown -= dt

        if (self.state in (self.STATE_PLAYING, self.STATE_CHECKING)) and self._cv_select_cooldown <= 0:
            cursor = self.cv_detector.get_cursor()

            # Update hover from hand cursor
            if cursor is not None:
                self.hovered_undo = self.undo_btn_rect.collidepoint(cursor) and len(self.history) > 0
                self.hovered_card = -1
                if not self.hovered_undo and self.state == self.STATE_PLAYING:
                    for i, card in enumerate(self.cards):
                        if card.rect.collidepoint(cursor) and not card.is_matched and not card.is_flipped:
                            self.hovered_card = i
                            break

            # Check for pinch selection
            if self.cv_detector.is_selecting() and cursor is not None:
                if self.undo_btn_rect.collidepoint(cursor) and len(self.history) > 0:
                    self._undo()
                    self._cv_select_cooldown = 0.8
                elif self.state == self.STATE_PLAYING:
                    for i, card in enumerate(self.cards):
                        if not card.is_matched and not card.is_flipped and card.rect.collidepoint(cursor):
                            self._handle_click(card.rect.center)
                            self._cv_select_cooldown = 0.8
                            break

    def run(self) -> dict:
        """Main game loop. Returns metrics dict."""
        self._init_pygame()
        self.start_time = time.time()

        try:
            while self.running:
                dt = self.clock.tick(Theme.FPS) / 1000.0

                # Events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            self.running = False
                        elif event.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                            if self.state in (self.STATE_PLAYING, self.STATE_CHECKING):
                                self._undo()
                        elif event.key in (pygame.K_u, pygame.K_BACKSPACE):
                            if self.state in (self.STATE_PLAYING, self.STATE_CHECKING):
                                self._undo()
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.state in (self.STATE_PLAYING, self.STATE_CHECKING) and self.undo_btn_rect.collidepoint(event.pos) and len(self.history) > 0:
                            self._undo()
                        else:
                            self._handle_click(event.pos)
                    elif event.type == pygame.MOUSEMOTION:
                        self.hovered_undo = False
                        if self.state in (self.STATE_PLAYING, self.STATE_CHECKING) and self.undo_btn_rect.collidepoint(event.pos) and len(self.history) > 0:
                            self.hovered_undo = True
                        if not self.cv_available:
                            self.hovered_card = -1
                            if self.state == self.STATE_PLAYING:
                                for i, card in enumerate(self.cards):
                                    if card.rect.collidepoint(event.pos) and not card.is_matched and not card.is_flipped:
                                        self.hovered_card = i
                                        break

                # Process CV hand tracking input
                self._process_cv_input(dt)

                # Update
                self._update(dt)

                # Draw
                self._draw_background()

                if self.state == self.STATE_READY:
                    self._draw_ready_screen()
                elif self.state == self.STATE_GAME_OVER:
                    self._draw_game_over()
                else:
                    self._draw_hud()
                    # Draw cards with hover effect
                    for i, card in enumerate(self.cards):
                        if i == self.hovered_card:
                            # Subtle hover glow
                            glow = pygame.Surface((card.rect.w + 8, card.rect.h + 8), pygame.SRCALPHA)
                            pygame.draw.rect(glow, (100, 200, 255, 40), (0, 0, card.rect.w + 8, card.rect.h + 8),
                                             border_radius=Theme.CARD_RADIUS + 2)
                            self.screen.blit(glow, (card.rect.x - 4, card.rect.y - 4))
                        card.draw(self.screen, self.fonts)

                    if self.state == self.STATE_LEVEL_UP:
                        self._draw_level_up()

                # Draw CV cursor overlay
                if self.cv_available and self.cv_detector:
                    self.cv_detector.draw_cursor_on_surface(self.screen)
                    self.cv_detector.draw_no_hand_warning(self.screen)

                pygame.display.flip()
        finally:
            self._stop_cv_detector()

        pygame.quit()

        duration = time.time() - self.start_time if self.start_time else 0
        return {
            "score": self.score,
            "pairs_found": self.total_pairs,
            "total_flips": self.total_flips,
            "levels_completed": self.levels_completed,
            "accuracy": round((self.total_pairs * 2) / max(1, self.total_flips) * 100, 1),
            "duration_seconds": round(duration, 1),
            "input_mode": "cv_hand_tracking" if self.cv_available else "mouse",
        }


def run(child_id: str = "") -> dict:
    """Entry point called by the launcher."""
    game = MemoryGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print(f"\nSession metrics: {metrics}")
