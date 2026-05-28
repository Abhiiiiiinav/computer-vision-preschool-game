"""
Reading Module — Word Builder Letter Tile Game
=================================================
Children spell words by clicking scrambled letter tiles into slots.
Progressive difficulty from 3-letter CVC words to longer words.

Usage:
    from modules.reading.reading_game import run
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
from core.game_api_integration import GameAPIIntegration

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


def _load_words_from_json():
    """Load words from JSON file, falling back to hardcoded WORDS_*.
    Returns (easy, medium, hard) lists of (word, hint, category) tuples.
    Only returns words that have a corresponding image in assets/images/ or its subdirectories.
    """
    filepath = os.path.join(DATA_DIR, "reading_words.json")

    def _has_image(word: str) -> bool:
        word_lower = word.lower()
        search_dirs = [IMAGES_DIR]
        try:
            if os.path.exists(IMAGES_DIR):
                for item in os.listdir(IMAGES_DIR):
                    item_path = os.path.join(IMAGES_DIR, item)
                    if os.path.isdir(item_path):
                        search_dirs.append(item_path)
        except OSError:
            pass

        for search_dir in search_dirs:
            try:
                if os.path.exists(search_dir):
                    for filename in os.listdir(search_dir):
                        if filename.lower().endswith(".png"):
                            name = os.path.splitext(filename)[0].lower()
                            if name == word_lower:
                                return True
            except OSError:
                pass
        return False

    easy, med, hard = [], [], []
    try:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data and len(data) > 0:
                easy = [(d["word"], d["hint"], d["category"]) for d in data if d.get("difficulty") == "easy" and _has_image(d["word"])]
                med = [(d["word"], d["hint"], d["category"]) for d in data if d.get("difficulty") == "medium" and _has_image(d["word"])]
                hard = [(d["word"], d["hint"], d["category"]) for d in data if d.get("difficulty") == "hard" and _has_image(d["word"])]
                if easy or med or hard:
                    return easy, med, hard
    except (json.JSONDecodeError, KeyError, FileNotFoundError) as e:
        print(f"[Reading] Warning: Could not load JSON data: {e}")

    # Fallback to filtered hardcoded lists
    easy = [w for w in WORDS_EASY if _has_image(w[0])]
    med = [w for w in WORDS_MEDIUM if _has_image(w[0])]
    hard = [w for w in WORDS_HARD if _has_image(w[0])]
    return easy, med, hard


# ─── WORD DATA (word, hint emoji, category) ────────────────
WORDS_EASY = [
    ("CAT", "🐱", "animal"), ("DOG", "🐶", "animal"), ("SUN", "☀️", "nature"),
    ("CUP", "🥤", "object"), ("BUS", "🚌", "vehicle"), ("HAT", "🎩", "clothing"),
    ("PIG", "🐷", "animal"), ("BED", "🛏️", "object"), ("BAT", "🦇", "animal"),
    ("FAN", "🌀", "object"), ("BEE", "🐝", "animal"), ("RAT", "🐀", "animal"),
]
WORDS_MEDIUM = [
    ("FISH", "🐟", "animal"), ("BOOK", "📖", "object"), ("TREE", "🌳", "nature"),
    ("MOON", "🌙", "nature"), ("DUCK", "🦆", "animal"), ("CAKE", "🎂", "food"),
    ("FROG", "🐸", "animal"), ("STAR", "⭐", "nature"), ("SHIP", "🚢", "vehicle"),
    ("BEAR", "🐻", "animal"), ("LION", "🦁", "animal"), ("PANDA", "🐼", "animal"),
    ("MANGO", "🥭", "food"), ("ONION", "🧅", "food"),
]
WORDS_HARD = [
    ("APPLE", "🍎", "food"), ("HOUSE", "🏠", "object"), ("WATER", "💧", "nature"),
    ("TRAIN", "🚂", "vehicle"), ("MOUSE", "🐭", "animal"), ("CLOUD", "☁️", "nature"),
    ("LEMON", "🍋", "food"), ("HORSE", "🐴", "animal"), ("PLANT", "🌱", "nature"),
    ("SMILE", "😊", "emotion"), ("CARROT", "🥕", "food"), ("POTATO", "🥔", "food"),
    ("TOMATO", "🍅", "food"), ("TIGER", "🐯", "animal"),
]


# Tile colors for letters
LETTER_COLORS = [
    (255, 130, 100), (100, 200, 255), (255, 200, 80), (150, 230, 130),
    (200, 150, 255), (255, 160, 200), (100, 220, 200), (255, 180, 100),
]


class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 60

    BG_TOP = (20, 35, 55)
    BG_BOT = (40, 60, 95)

    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 200, 230)
    TEXT_MUTED = (120, 140, 170)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (30, 45, 70)

    SLOT_BG = (50, 65, 100)
    SLOT_BORDER = (100, 120, 170)
    SLOT_FILLED = (80, 200, 140)
    TILE_BG = (65, 80, 120)
    TILE_HOVER = (90, 110, 160)
    TILE_BORDER = (120, 140, 190)
    TILE_RADIUS = 12

    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


class LetterTile:
    """A draggable letter tile."""
    def __init__(self, letter: str, index: int, rect: pygame.Rect, color: Tuple):
        self.letter = letter
        self.index = index
        self.rect = rect
        self.color = color
        self.placed = False       # If tile is placed in a slot
        self.slot_index = -1      # Which slot it's in
        self.home_rect = rect.copy()  # Original position

    def reset(self):
        self.placed = False
        self.slot_index = -1
        self.rect = self.home_rect.copy()


class ReadingGame(GameAPIIntegration):
    """Word Builder Reading Game."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_CORRECT = "correct"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        # Initialize parent GameAPIIntegration
        super().__init__(
            child_id=child_id,
            module_name="reading",
            category="words"
        )
        
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Build word list with difficulty tiers (from JSON or hardcoded fallback)
        self.words = []
        easy, med, hard = _load_words_from_json()
        random.shuffle(easy)
        random.shuffle(med)
        random.shuffle(hard)
        # Mix: 4 easy, 3 medium, 3 hard
        self.words = easy[:4] + med[:3] + hard[:3]
        self.current_index = 0

        # Current word state
        self.current_word = ""
        self.current_hint = ""
        self.tiles: List[LetterTile] = []
        self.slots: List[pygame.Rect] = []
        self.slot_contents: List[Optional[int]] = []  # tile index or None

        # Feedback
        self.correct_timer = 0.0

        # Stats
        self.score = 0
        self.words_completed = 0
        self.total_attempts = 0
        self.mistakes = 0
        self.start_time = 0.0

        # Hover
        self.hovered_tile = -1
        self.hovered_slot = -1
        self.hovered_undo = False

        # Undo history
        self.history = []
        self.undo_btn_rect = pygame.Rect(740, 8, 110, 34)

        # CV-based hand tracking
        self.cv_detector = None
        self.cv_available = False
        self._cv_select_cooldown = 0.0

    def _init_pygame(self):
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("[BOOK] Reading - Word Builder")
        self.clock = pygame.time.Clock()

        family = None
        for f in Theme.FONT_FAMILIES:
            try:
                if pygame.font.SysFont(f, 20):
                    family = f
                    break
            except Exception:
                continue

        self.fonts = {
            "title": pygame.font.SysFont(family, 48, bold=True),
            "subtitle": pygame.font.SysFont(family, 26),
            "body": pygame.font.SysFont(family, 22),
            "small": pygame.font.SysFont(family, 16),
            "letter": pygame.font.SysFont(family, 44, bold=True),
            "emoji_big": pygame.font.SysFont(family, 80),
            "hud": pygame.font.SysFont(family, 22),
            "huge": pygame.font.SysFont(family, 56, bold=True),
            "hint": pygame.font.SysFont(family, 24),
        }

        # Load hint images from assets/images/
        self._image_cache = {}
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
                            self._image_cache[name] = pygame.transform.smoothscale(img, (100, 100))
                        except Exception:
                            pass
            except OSError:
                pass
        print(f"[Reading] Loaded {len(self._image_cache)} hint images")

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
                camera_window_name="Reading - Hand Tracking",
            )
            self.cv_available = self.cv_detector.start()
            if self.cv_available:
                print("[Reading] CV hand tracking enabled \u2014 point and pinch to pick letters!")
            else:
                print("[Reading] CV not available, using mouse/click mode")
        except ImportError:
            print("[Reading] CVAnswerDetector not found, using mouse/click mode")
            self.cv_available = False

    def _stop_cv_detector(self):
        """Stop the CV detector and release camera."""
        if self.cv_detector is not None:
            self.cv_detector.stop()
            self.cv_detector = None
            self.cv_available = False

    def _load_word(self):
        """Load the next word."""
        if self.current_index >= len(self.words):
            self.state = self.STATE_GAME_OVER
            return

        word, hint, _ = self.words[self.current_index]
        self.current_word = word
        self.current_hint = hint

        # Create slots (top area)
        slot_size = 70
        gap = 12
        total_w = len(word) * slot_size + (len(word) - 1) * gap
        start_x = (Theme.WIDTH - total_w) // 2
        slot_y = 350

        self.slots = []
        self.slot_contents = [None] * len(word)
        for i in range(len(word)):
            x = start_x + i * (slot_size + gap)
            self.slots.append(pygame.Rect(x, slot_y, slot_size, slot_size))

        # Create scrambled tiles (bottom area)
        letters = list(word)
        random.shuffle(letters)
        tile_size = 70
        tile_gap = 14
        total_tile_w = len(letters) * tile_size + (len(letters) - 1) * tile_gap
        tile_start_x = (Theme.WIDTH - total_tile_w) // 2
        tile_y = 550

        self.tiles = []
        for i, letter in enumerate(letters):
            x = tile_start_x + i * (tile_size + tile_gap)
            color = LETTER_COLORS[i % len(LETTER_COLORS)]
            self.tiles.append(LetterTile(letter, i, pygame.Rect(x, tile_y, tile_size, tile_size), color))

        self.hovered_tile = -1
        self.hovered_slot = -1
        self.history = []

    def _save_state(self):
        """Save a snapshot of the current spelling board to history."""
        snapshot = {
            "tile_states": [(t.placed, t.slot_index, t.rect.copy()) for t in self.tiles],
            "slot_contents": list(self.slot_contents),
            "score": self.score,
            "total_attempts": self.total_attempts,
            "mistakes": self.mistakes,
        }
        self.history.append(snapshot)

    def _undo(self):
        """Revert to the last saved spelling board snapshot."""
        if not self.history:
            return
        snapshot = self.history.pop()
        for i, (placed, slot_index, r) in enumerate(snapshot["tile_states"]):
            self.tiles[i].placed = placed
            self.tiles[i].slot_index = slot_index
            self.tiles[i].rect = r
        self.slot_contents = list(snapshot["slot_contents"])
        self.score = snapshot["score"]
        self.total_attempts = snapshot["total_attempts"]
        self.mistakes = snapshot["mistakes"]

    def _find_next_empty_slot(self) -> int:
        for i, content in enumerate(self.slot_contents):
            if content is None:
                return i
        return -1

    def _handle_click(self, pos: Tuple[int, int]):
        if self.state == self.STATE_READY:
            self.state = self.STATE_PLAYING
            self.start_time = time.time()
            self._load_word()
            return

        if self.state == self.STATE_GAME_OVER:
            self.running = False
            return

        if self.state == self.STATE_CORRECT:
            return

        if self.state != self.STATE_PLAYING:
            return

        # Check if clicking a placed slot (to remove tile)
        for i, rect in enumerate(self.slots):
            if rect.collidepoint(pos) and self.slot_contents[i] is not None:
                self._save_state()
                tile_idx = self.slot_contents[i]
                self.tiles[tile_idx].reset()
                self.slot_contents[i] = None
                return

        # Check if clicking an unplaced tile
        for i, tile in enumerate(self.tiles):
            if not tile.placed and tile.rect.collidepoint(pos):
                slot_idx = self._find_next_empty_slot()
                if slot_idx >= 0:
                    self._save_state()
                    tile.placed = True
                    tile.slot_index = slot_idx
                    tile.rect = self.slots[slot_idx].copy()
                    self.slot_contents[slot_idx] = i
                    self.total_attempts += 1

                    # Check if word is complete
                    if all(s is not None for s in self.slot_contents):
                        # Build the spelled word
                        spelled = ""
                        for s_idx in range(len(self.slot_contents)):
                            t_idx = self.slot_contents[s_idx]
                            spelled += self.tiles[t_idx].letter

                        if spelled == self.current_word:
                            # Correct!
                            self.words_completed += 1
                            self.score += 15 + max(0, 10 - self.mistakes)
                            self.state = self.STATE_CORRECT
                            self.correct_timer = time.time()
                        else:
                            # Wrong — shake and reset all
                            self.mistakes += 1
                            for tile in self.tiles:
                                tile.reset()
                            self.slot_contents = [None] * len(self.current_word)
                break

    def _update(self, dt: float):
        if self.state == self.STATE_CORRECT:
            if time.time() - self.correct_timer > 2.0:
                self.current_index += 1
                self._load_word()
                if self.state != self.STATE_GAME_OVER:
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
        hud_rect = pygame.Rect(0, 0, Theme.WIDTH, 50)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud_rect)

        score = self.fonts["hud"].render(f"Score: {self.score}", True, Theme.GOLD)
        self.screen.blit(score, (20, 13))

        progress = self.fonts["hud"].render(
            f"Word {self.current_index + 1}/{len(self.words)}", True, Theme.TEXT_PRIMARY
        )
        self.screen.blit(progress, progress.get_rect(center=(Theme.WIDTH // 2, 25)))

        words_done = self.fonts["hud"].render(f"[OK] {self.words_completed}", True, Theme.SUCCESS)
        self.screen.blit(words_done, words_done.get_rect(right=Theme.WIDTH - 20, centery=25))

        # Draw Undo Button in HUD
        if self.state == self.STATE_PLAYING:
            has_history = len(self.history) > 0
            if has_history:
                btn_bg = (90, 110, 160) if self.hovered_undo else Theme.TILE_BG
                btn_border = Theme.GOLD if self.hovered_undo else Theme.TILE_BORDER
                text_color = Theme.TEXT_PRIMARY
            else:
                btn_bg = (30, 40, 65)
                btn_border = (50, 65, 100)
                text_color = Theme.TEXT_MUTED

            pygame.draw.rect(self.screen, btn_bg, self.undo_btn_rect, border_radius=8)
            pygame.draw.rect(self.screen, btn_border, self.undo_btn_rect, 2, border_radius=8)
            
            try:
                undo_text = self.fonts["hud"].render("↩ Undo", True, text_color)
            except Exception:
                undo_text = self.fonts["hud"].render("Undo", True, text_color)
            
            undo_rect = undo_text.get_rect(center=self.undo_btn_rect.center)
            self.screen.blit(undo_text, undo_rect)

    def _draw_hint(self):
        """Draw the hint image and instruction."""
        # Try to load image for the current word
        word_key = self.current_word.lower()
        hint_image = self._image_cache.get(word_key)
        
        if hint_image:
            # Show PNG image
            img_rect = hint_image.get_rect(center=(Theme.WIDTH // 2, 150))
            self.screen.blit(hint_image, img_rect)
        else:
            # Fallback: draw the word name in a decorative circle
            circle_color = (80, 100, 150)
            pygame.draw.circle(self.screen, circle_color, (Theme.WIDTH // 2, 150), 50)
            pygame.draw.circle(self.screen, Theme.TEXT_MUTED, (Theme.WIDTH // 2, 150), 50, 2)
            word_surf = self.fonts["hint"].render(self.current_word, True, Theme.TEXT_PRIMARY)
            word_rect = word_surf.get_rect(center=(Theme.WIDTH // 2, 150))
            self.screen.blit(word_surf, word_rect)

        # Word category/length hint
        hint_text = f"Spell the word! ({len(self.current_word)} letters)"
        hint = self.fonts["hint"].render(hint_text, True, Theme.TEXT_SECONDARY)
        self.screen.blit(hint, hint.get_rect(center=(Theme.WIDTH // 2, 250)))

    def _draw_slots(self):
        """Draw the letter slots."""
        for i, rect in enumerate(self.slots):
            if self.slot_contents[i] is not None:
                # Filled slot
                tile_idx = self.slot_contents[i]
                tile = self.tiles[tile_idx]
                pygame.draw.rect(self.screen, tile.color, rect, border_radius=Theme.TILE_RADIUS)
                pygame.draw.rect(self.screen, Theme.TEXT_PRIMARY, rect, 3, border_radius=Theme.TILE_RADIUS)

                letter_surf = self.fonts["letter"].render(tile.letter, True, Theme.TEXT_PRIMARY)
                self.screen.blit(letter_surf, letter_surf.get_rect(center=rect.center))
            else:
                # Empty slot
                is_next = (i == self._find_next_empty_slot())

                bg = Theme.SLOT_BG
                border = Theme.SUCCESS if is_next else Theme.SLOT_BORDER
                border_w = 3 if is_next else 2

                pygame.draw.rect(self.screen, bg, rect, border_radius=Theme.TILE_RADIUS)
                pygame.draw.rect(self.screen, border, rect, border_w, border_radius=Theme.TILE_RADIUS)

                # Slot number
                num = self.fonts["small"].render(str(i + 1), True, Theme.TEXT_MUTED)
                self.screen.blit(num, num.get_rect(center=(rect.centerx, rect.bottom - 12)))

        # Arrow between slots and tiles
        arrow = self.fonts["body"].render("[^] Click letters below", True, Theme.TEXT_MUTED)
        self.screen.blit(arrow, arrow.get_rect(center=(Theme.WIDTH // 2, 470)))

    def _draw_tiles(self):
        """Draw the scrambled letter tiles."""
        for i, tile in enumerate(self.tiles):
            if tile.placed:
                continue

            is_hover = (i == self.hovered_tile)
            bg = Theme.TILE_HOVER if is_hover else tile.color
            draw_rect = tile.rect.copy()
            if is_hover:
                draw_rect.inflate_ip(6, 6)

            pygame.draw.rect(self.screen, bg, draw_rect, border_radius=Theme.TILE_RADIUS)
            pygame.draw.rect(self.screen, Theme.TEXT_PRIMARY, draw_rect, 2, border_radius=Theme.TILE_RADIUS)

            letter_surf = self.fonts["letter"].render(tile.letter, True, Theme.TEXT_PRIMARY)
            self.screen.blit(letter_surf, letter_surf.get_rect(center=draw_rect.center))

    def _draw_correct_feedback(self):
        """Draw word-correct celebration."""
        overlay = pygame.Surface((Theme.WIDTH, Theme.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        self.screen.blit(overlay, (0, 0))

        bounce = math.sin(time.time() * 4) * 8
        text = self.fonts["huge"].render(f"[OK] {self.current_word}!", True, Theme.SUCCESS)
        self.screen.blit(text, text.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2 + bounce)))

        sub = self.fonts["subtitle"].render("Great spelling!", True, Theme.GOLD)
        self.screen.blit(sub, sub.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2 + 60)))

    def _draw_ready_screen(self):
        bounce = math.sin(time.time() * 2) * 8
        title = self.fonts["title"].render("[BOOK] Word Builder", True, Theme.TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(center=(Theme.WIDTH // 2, 250 + bounce)))

        desc = self.fonts["subtitle"].render("Look at the picture clue and spell the word!", True, Theme.TEXT_SECONDARY)
        self.screen.blit(desc, desc.get_rect(center=(Theme.WIDTH // 2, 330)))

        alpha = int(180 + 75 * math.sin(time.time() * 3))
        hint = self.fonts["body"].render("Click anywhere to start!", True, (alpha, alpha, min(255, alpha + 40)))
        self.screen.blit(hint, hint.get_rect(center=(Theme.WIDTH // 2, 430)))

    def _draw_game_over(self):
        duration = time.time() - self.start_time if self.start_time else 0
        accuracy = (self.words_completed / max(1, len(self.words))) * 100

        title = self.fonts["huge"].render("[BOOK] Great Reading! [BOOK]", True, Theme.GOLD)
        self.screen.blit(title, title.get_rect(center=(Theme.WIDTH // 2, 150)))

        stars_count = 3 if accuracy >= 80 else 2 if accuracy >= 50 else 1
        stars = "* " * stars_count
        star_surf = self.fonts["huge"].render(stars.strip(), True, Theme.GOLD)
        self.screen.blit(star_surf, star_surf.get_rect(center=(Theme.WIDTH // 2, 240)))

        box_w, box_h = 400, 200
        box_x = (Theme.WIDTH - box_w) // 2
        box_y = 300
        pygame.draw.rect(self.screen, Theme.HUD_BG, (box_x, box_y, box_w, box_h), border_radius=16)

        stats = [
            (f"Score: {self.score}", Theme.GOLD),
            (f"Words Spelled: {self.words_completed}/{len(self.words)}", Theme.SUCCESS),
            (f"Mistakes: {self.mistakes}", Theme.DANGER if self.mistakes > 5 else Theme.TEXT_SECONDARY),
            (f"Time: {int(duration)}s", Theme.TEXT_SECONDARY),
        ]
        for i, (text, color) in enumerate(stats):
            s = self.fonts["body"].render(text, True, color)
            self.screen.blit(s, s.get_rect(center=(Theme.WIDTH // 2, box_y + 35 + i * 42)))

        hint = self.fonts["body"].render("Click anywhere to finish", True, Theme.TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(center=(Theme.WIDTH // 2, 560)))

    def _process_cv_input(self, dt: float):
        """Process CV hand tracking input for tile selection."""
        if not self.cv_available or self.cv_detector is None:
            return

        self.cv_detector.update()

        if self._cv_select_cooldown > 0:
            self._cv_select_cooldown -= dt

        if self.state == self.STATE_PLAYING and self._cv_select_cooldown <= 0:
            cursor = self.cv_detector.get_cursor()

            if cursor is not None:
                # Update hover states
                self.hovered_undo = self.undo_btn_rect.collidepoint(cursor) and len(self.history) > 0
                self.hovered_tile = -1
                if not self.hovered_undo:
                    for i, tile in enumerate(self.tiles):
                        if not tile.placed and tile.rect.collidepoint(cursor):
                            self.hovered_tile = i
                            break

            # Check for pinch selection
            if self.cv_detector.is_selecting() and cursor is not None:
                if self.undo_btn_rect.collidepoint(cursor) and len(self.history) > 0:
                    self._undo()
                    self._cv_select_cooldown = 0.8
                else:
                    for i, tile in enumerate(self.tiles):
                        if not tile.placed and tile.rect.collidepoint(cursor):
                            self._handle_click(tile.rect.center)
                            self._cv_select_cooldown = 0.6
                            break

    def run(self) -> dict:
        self._init_pygame()
        self.start_time = time.time()

        try:
            while self.running:
                dt = self.clock.tick(Theme.FPS) / 1000.0

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            self.running = False
                        elif event.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                            if self.state == self.STATE_PLAYING:
                                self._undo()
                        elif event.key in (pygame.K_u, pygame.K_BACKSPACE):
                            if self.state == self.STATE_PLAYING:
                                self._undo()
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.state == self.STATE_PLAYING and self.undo_btn_rect.collidepoint(event.pos) and len(self.history) > 0:
                            self._undo()
                        else:
                            self._handle_click(event.pos)
                    elif event.type == pygame.MOUSEMOTION:
                        self.hovered_undo = False
                        if self.state == self.STATE_PLAYING and self.undo_btn_rect.collidepoint(event.pos) and len(self.history) > 0:
                            self.hovered_undo = True
                        if not self.cv_available:
                            self.hovered_tile = -1
                            if self.state == self.STATE_PLAYING:
                                for i, tile in enumerate(self.tiles):
                                    if not tile.placed and tile.rect.collidepoint(event.pos):
                                        self.hovered_tile = i
                                        break

                # Process CV hand tracking input
                self._process_cv_input(dt)

                self._update(dt)
                self._draw_background()

                if self.state == self.STATE_READY:
                    self._draw_ready_screen()
                elif self.state == self.STATE_GAME_OVER:
                    self._draw_game_over()
                else:
                    self._draw_hud()
                    self._draw_hint()
                    self._draw_slots()
                    self._draw_tiles()
                    if self.state == self.STATE_CORRECT:
                        self._draw_correct_feedback()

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
            "words_completed": self.words_completed,
            "total_attempts": self.total_attempts,
            "mistakes": self.mistakes,
            "accuracy": round((self.words_completed / max(1, len(self.words))) * 100, 1),
            "duration_seconds": round(duration, 1),
            "input_mode": "cv_hand_tracking" if self.cv_available else "mouse",
        }


def run(child_id: str = "") -> dict:
    game = ReadingGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print(f"\nSession metrics: {metrics}")
