"""
Who's That? Game Module — Progressive Clue-Based Deduction Game
================================================================
Educational game where children identify mystery objects using minimal clues,
developing attention and logical reasoning.

Usage:
    from modules.whos_that.whos_that_game import run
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


def _load_riddles_from_json():
    """Load riddles from JSON file, falling back to hardcoded RIDDLES."""
    filepath = os.path.join(DATA_DIR, "whos_that_riddles.json")
    try:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data and len(data) > 0:
                return data
    except (json.JSONDecodeError, KeyError, FileNotFoundError) as e:
        print(f"[Who's That] Warning: Could not load JSON data: {e}")
    return list(RIDDLES)


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 60

    # Backgrounds
    BG_TOP = (40, 30, 60)
    BG_BOT = (70, 50, 90)

    # UI Colors
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (200, 180, 230)
    TEXT_MUTED = (140, 120, 170)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (50, 40, 70)

    # Card Colors
    CARD_BG = (90, 70, 120)
    CARD_HOVER = (120, 100, 150)
    CARD_BORDER = (150, 130, 180)
    CLUE_BUTTON = (100, 80, 130)
    CLUE_REVEALED = (70, 200, 150)

    # Fonts
    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


# ─── RIDDLE DATA ──────────────────────────────────────────
RIDDLES = [
    {
        "answer": "Elephant",
        "emoji": "🐘",
        "clues": {
            "habitat": "Lives in Africa and Asia",
            "sound": "Makes a loud trumpet sound",
            "feature": "Has a long trunk and big ears"
        },
        "options": ["Elephant", "Giraffe", "Lion", "Zebra"]
    },
    {
        "answer": "Apple",
        "emoji": "🍎",
        "clues": {
            "habitat": "Grows on trees in orchards",
            "sound": "Makes a crunch when you bite it",
            "feature": "Round red or green fruit"
        },
        "options": ["Apple", "Banana", "Orange", "Grape"]
    },
    {
        "answer": "Firefighter",
        "emoji": "🚒",
        "clues": {
            "habitat": "Works at the fire station",
            "sound": "Rides trucks with loud sirens",
            "feature": "Wears a helmet and helps people"
        },
        "options": ["Firefighter", "Police", "Doctor", "Teacher"]
    },
    {
        "answer": "Cat",
        "emoji": "🐱",
        "clues": {
            "habitat": "Lives in homes as a pet",
            "sound": "Says meow and purrs",
            "feature": "Has whiskers and soft fur"
        },
        "options": ["Cat", "Dog", "Rabbit", "Hamster"]
    },
    {
        "answer": "Banana",
        "emoji": "🍌",
        "clues": {
            "habitat": "Grows in tropical places",
            "sound": "Peels with a soft sound",
            "feature": "Long yellow fruit"
        },
        "options": ["Banana", "Apple", "Orange", "Pear"]
    },
    {
        "answer": "Frog",
        "emoji": "🐸",
        "clues": {
            "habitat": "Lives near ponds and water",
            "sound": "Says ribbit ribbit",
            "feature": "Hops and has long legs"
        },
        "options": ["Frog", "Fish", "Duck", "Goat"]
    },
    {
        "answer": "Doctor",
        "emoji": "👨‍⚕️",
        "clues": {
            "habitat": "Works at the hospital",
            "sound": "Uses a stethoscope",
            "feature": "Helps sick people feel better"
        },
        "options": ["Doctor", "Nurse", "Teacher", "Chef"]
    },
    {
        "answer": "Bee",
        "emoji": "🐝",
        "clues": {
            "habitat": "Lives in hives with other bees",
            "sound": "Makes a buzzing sound",
            "feature": "Yellow and black stripes"
        },
        "options": ["Bee", "Butterfly", "Ladybug", "Ant"]
    },
    {
        "answer": "Lion",
        "emoji": "🦁",
        "clues": {
            "habitat": "Lives in Africa on the savanna",
            "sound": "Makes a loud roar",
            "feature": "Has a big mane around its head"
        },
        "options": ["Lion", "Tiger", "Bear", "Wolf"]
    },
    {
        "answer": "Carrot",
        "emoji": "🥕",
        "clues": {
            "habitat": "Grows underground in gardens",
            "sound": "Crunches when you eat it",
            "feature": "Orange vegetable with green top"
        },
        "options": ["Carrot", "Potato", "Tomato", "Corn"]
    },
    {
        "answer": "Penguin",
        "emoji": "🐧",
        "clues": {
            "habitat": "Lives in cold icy places",
            "sound": "Makes honking sounds",
            "feature": "Black and white bird that can't fly"
        },
        "options": ["Penguin", "Duck", "Owl", "Parrot"]
    },
    {
        "answer": "Pizza",
        "emoji": "🍕",
        "clues": {
            "habitat": "Made in restaurants and kitchens",
            "sound": "Sizzles in the oven",
            "feature": "Round with cheese and toppings"
        },
        "options": ["Pizza", "Burger", "Pasta", "Sandwich"]
    },
    {
        "answer": "Butterfly",
        "emoji": "🦋",
        "clues": {
            "habitat": "Flies in gardens and fields",
            "sound": "Flutters silently",
            "feature": "Has colorful wings"
        },
        "options": ["Butterfly", "Bee", "Bird", "Dragonfly"]
    },
    {
        "answer": "Teacher",
        "emoji": "👩‍🏫",
        "clues": {
            "habitat": "Works at school in classrooms",
            "sound": "Talks and explains lessons",
            "feature": "Helps children learn new things"
        },
        "options": ["Teacher", "Principal", "Librarian", "Coach"]
    },
    {
        "answer": "Fish",
        "emoji": "🐟",
        "clues": {
            "habitat": "Lives underwater in oceans",
            "sound": "Swims silently",
            "feature": "Has fins and scales"
        },
        "options": ["Fish", "Shark", "Panda", "Whale"]
    },
    {
        "answer": "Strawberry",
        "emoji": "🍓",
        "clues": {
            "habitat": "Grows on plants close to ground",
            "sound": "Soft when you bite it",
            "feature": "Red fruit with tiny seeds outside"
        },
        "options": ["Strawberry", "Cherry", "Raspberry", "Grape"]
    },
    {
        "answer": "Dog",
        "emoji": "🐶",
        "clues": {
            "habitat": "Lives with families as a pet",
            "sound": "Says woof and barks",
            "feature": "Wags tail when happy"
        },
        "options": ["Dog", "Cat", "Rabbit", "Hamster"]
    },
    {
        "answer": "Sun",
        "emoji": "☀️",
        "clues": {
            "habitat": "Shines in the sky during day",
            "sound": "Silent but gives warmth",
            "feature": "Bright yellow and very hot"
        },
        "options": ["Sun", "Moon", "Star", "Cloud"]
    },
    {
        "answer": "Tree",
        "emoji": "🌳",
        "clues": {
            "habitat": "Grows in forests and parks",
            "sound": "Leaves rustle in the wind",
            "feature": "Has branches and green leaves"
        },
        "options": ["Tree", "Bush", "Flower", "Grass"]
    },
    {
        "answer": "Rainbow",
        "emoji": "🌈",
        "clues": {
            "habitat": "Appears in sky after rain",
            "sound": "Silent and beautiful",
            "feature": "Has many colors in an arc"
        },
        "options": ["Rainbow", "Cloud", "Lightning", "Sunset"]
    }
]


# ─── RIDDLE CLASS ─────────────────────────────────────────
class Riddle:
    """Represents a mystery object with progressive clues."""

    def __init__(self, data: dict):
        self.answer = data["answer"]
        self.emoji = data.get("emoji", "")
        self.clues = data["clues"]
        self.options = data["options"].copy()
        random.shuffle(self.options)
        self.clues_revealed: List[str] = []

    def reveal_clue(self, clue_type: str) -> str:
        """Reveal a specific clue and return its text."""
        if clue_type not in self.clues_revealed:
            self.clues_revealed.append(clue_type)
        return self.clues[clue_type]

    def calculate_stars(self) -> int:
        """Calculate star rating based on clues used.
        
        2 clues are given free at start = 3 stars.
        Using the 3rd clue costs points = 1 star.
        """
        clues_used = len(self.clues_revealed)
        if clues_used <= 2:
            return 3  # Answered with free clues only
        return 1      # Used the extra 3rd clue


# ─── ANSWER CARD CLASS ────────────────────────────────────
class AnswerCard:
    """Represents a clickable answer option."""

    def __init__(self, text: str, rect: pygame.Rect, emoji: str, image: pygame.Surface = None):
        self.text = text
        self.rect = rect
        self.emoji = emoji
        self.image = image
        self.hover = False
        self.enabled = False

    def draw(self, surface: pygame.Surface, fonts: dict):
        """Render card with image and label."""
        # Determine color
        if not self.enabled:
            bg_color = (60, 50, 80)
            border_color = (100, 90, 120)
            text_color = Theme.TEXT_MUTED
        elif self.hover:
            bg_color = Theme.CARD_HOVER
            border_color = Theme.CARD_BORDER
            text_color = Theme.TEXT_PRIMARY
        else:
            bg_color = Theme.CARD_BG
            border_color = Theme.CARD_BORDER
            text_color = Theme.TEXT_PRIMARY

        # Draw card
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=12)
        border_width = 4 if self.hover else 2
        pygame.draw.rect(surface, border_color, self.rect, border_width, border_radius=12)

        # Draw image or fallback text
        if self.image:
            img_rect = self.image.get_rect(center=(self.rect.centerx, self.rect.centery - 15))
            surface.blit(self.image, img_rect)
        else:
            # Fallback: draw text initial in a circle
            initial = self.text[0] if self.text else "?"
            circle_color = (120, 100, 160)
            pygame.draw.circle(surface, circle_color, (self.rect.centerx, self.rect.centery - 15), 30)
            init_surf = fonts["emoji"].render(initial, True, text_color)
            init_rect = init_surf.get_rect(center=(self.rect.centerx, self.rect.centery - 15))
            surface.blit(init_surf, init_rect)

        # Draw text
        text_surf = fonts["small"].render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=(self.rect.centerx, self.rect.centery + 30))
        surface.blit(text_surf, text_rect)


# ─── MAIN GAME ─────────────────────────────────────────────
class WhosThatGame:
    """Main game controller for clue-based deduction."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_FEEDBACK = "feedback"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Game data
        self.riddles = _load_riddles_from_json()
        random.shuffle(self.riddles)
        self.current_riddle_index = 0
        self.current_riddle: Optional[Riddle] = None
        self.answer_cards: List[AnswerCard] = []

        # Stats
        self.riddles_attempted = 0
        self.riddles_solved = 0
        self.total_clues_used = 0
        self.total_stars = 0
        self.start_time = 0.0

        # UI
        self.ready_timer = 2.0
        self.feedback_timer = 0.0
        self.feedback_message = ""
        self.feedback_correct = False
        self.stars_earned = 0

        # Clue buttons
        self.clue_buttons = {}

        # CV-based hand tracking answer detector
        self.cv_detector = None
        self.cv_available = False
        self._cv_select_cooldown = 0.0

    def _init_pygame(self):
        """Initialize Pygame window and resources."""
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("🔍 Who's That?")
        self.clock = pygame.time.Clock()

        # Load fonts with fallback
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
            "small": pygame.font.SysFont(family, 18),
            "hud": pygame.font.SysFont(family, 24),
            "huge": pygame.font.SysFont(family, 64, bold=True),
            "emoji": pygame.font.SysFont(family, 48),
        }

        # Load hint images from assets/images/
        self._image_cache = {}
        self._load_images()

        # Initialize CV-based hand tracking
        self._init_cv_detector()

    def _init_cv_detector(self):
        """Initialize the CV hand tracking answer detector."""
        try:
            from core.cv_answer_detector import CVAnswerDetector
            self.cv_detector = CVAnswerDetector(
                game_width=Theme.WIDTH,
                game_height=Theme.HEIGHT,
                show_camera_window=True,
                camera_window_name="Who's That? - Hand Tracking",
            )
            self.cv_available = self.cv_detector.start()
            if self.cv_available:
                print("[Who's That] CV hand tracking enabled \u2014 point and pinch to answer!")
            else:
                print("[Who's That] CV not available, using mouse/click mode")
        except ImportError:
            print("[Who's That] CVAnswerDetector not found, using mouse/click mode")
            self.cv_available = False

    def _stop_cv_detector(self):
        """Stop the CV detector and release camera."""
        if self.cv_detector is not None:
            self.cv_detector.stop()
            self.cv_detector = None
            self.cv_available = False

    def _load_images(self):
        """Load PNG images from assets/images/ for answer cards."""
        # Search all subdirectories and root of IMAGES_DIR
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
                            # Scale to card-sized (60x60 for answer cards)
                            self._image_cache[name] = {
                                "card": pygame.transform.smoothscale(img, (60, 60)),
                                "large": pygame.transform.smoothscale(img, (150, 150)),
                            }
                        except Exception as e:
                            print(f"[Who's That] Could not load image {filepath}: {e}")
            except OSError:
                pass

        print(f"[Who's That] Loaded {len(self._image_cache)} images")

    def _get_image(self, name: str, size: str = "card") -> Optional[pygame.Surface]:
        """Get a cached image by name (case-insensitive)."""
        key = name.lower().replace(" ", "_")
        entry = self._image_cache.get(key)
        if entry:
            return entry.get(size)
        return None

    def setup_riddle(self):
        """Load the next riddle."""
        if self.current_riddle_index >= len(self.riddles):
            self.state = self.STATE_GAME_OVER
            return

        riddle_data = self.riddles[self.current_riddle_index]
        self.current_riddle = Riddle(riddle_data)
        self.riddles_attempted += 1

        # Create clue buttons
        clue_types = ["habitat", "sound", "feature"]
        button_width = 200
        button_height = 50
        button_spacing = 30
        start_x = (Theme.WIDTH - (button_width * 3 + button_spacing * 2)) // 2
        y = 320

        self.clue_buttons = {}
        for i, clue_type in enumerate(clue_types):
            x = start_x + i * (button_width + button_spacing)
            rect = pygame.Rect(x, y, button_width, button_height)
            self.clue_buttons[clue_type] = {
                "rect": rect,
                "revealed": False,
                "hover": False
            }

        # Auto-reveal first 2 clues (habitat + sound) as free hints
        for clue_type in ["habitat", "sound"]:
            self.clue_buttons[clue_type]["revealed"] = True
            self.current_riddle.reveal_clue(clue_type)

        # Create answer cards
        self.answer_cards = []
        card_width = 180
        card_height = 120
        card_spacing = 30
        start_x = (Theme.WIDTH - (card_width * 4 + card_spacing * 3)) // 2
        y = 550

        # Get emoji for each option
        emoji_map = {r["answer"]: r["emoji"] for r in RIDDLES}
        
        for i, option in enumerate(self.current_riddle.options):
            x = start_x + i * (card_width + card_spacing)
            rect = pygame.Rect(x, y, card_width, card_height)
            emoji = emoji_map.get(option, "")
            # Try to load image for this option
            card_image = self._get_image(option, "card")
            card = AnswerCard(option, rect, emoji, card_image)
            card.enabled = True  # Cards enabled from start since 2 clues are given
            self.answer_cards.append(card)

    def handle_clue_click(self, pos: Tuple[int, int]):
        """Handle clue button clicks."""
        if self.state != self.STATE_PLAYING:
            return

        for clue_type, button in self.clue_buttons.items():
            if button["rect"].collidepoint(pos) and not button["revealed"]:
                button["revealed"] = True
                self.current_riddle.reveal_clue(clue_type)
                break  # Only one clue per click

    def handle_answer_click(self, pos: Tuple[int, int]):
        """Handle answer card clicks."""
        if self.state != self.STATE_PLAYING:
            return

        # Check if at least one clue revealed
        if len(self.current_riddle.clues_revealed) == 0:
            return

        for card in self.answer_cards:
            if card.enabled and card.rect.collidepoint(pos):
                # Validate answer
                is_correct = (card.text == self.current_riddle.answer)
                clues_used = len(self.current_riddle.clues_revealed)
                
                self.total_clues_used += clues_used
                
                if is_correct:
                    self.riddles_solved += 1
                    self.stars_earned = self.current_riddle.calculate_stars()
                    self.total_stars += self.stars_earned
                    self.feedback_message = f"Correct! It's a {self.current_riddle.answer}!"
                    self.feedback_correct = True
                else:
                    self.stars_earned = 0
                    self.feedback_message = f"Not quite! It was a {self.current_riddle.answer}."
                    self.feedback_correct = False
                
                self.state = self.STATE_FEEDBACK
                self.feedback_timer = 3.0
                break

    def _update(self, dt: float):
        """Update game state."""
        # Update hover states
        mouse_pos = pygame.mouse.get_pos()
        
        if self.state == self.STATE_PLAYING:
            # Update clue button hovers
            for button in self.clue_buttons.values():
                if not button["revealed"]:
                    button["hover"] = button["rect"].collidepoint(mouse_pos)
            
            # Update answer card hovers
            for card in self.answer_cards:
                if card.enabled:
                    card.hover = card.rect.collidepoint(mouse_pos)

        # State-specific updates
        if self.state == self.STATE_READY:
            self.ready_timer -= dt
            if self.ready_timer <= 0:
                self.state = self.STATE_PLAYING
                self.setup_riddle()
                self.start_time = time.time()

        elif self.state == self.STATE_FEEDBACK:
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                self.current_riddle_index += 1
                if self.current_riddle_index >= len(self.riddles):
                    self.state = self.STATE_GAME_OVER
                else:
                    self.setup_riddle()
                    self.state = self.STATE_PLAYING

    def _draw_background(self):
        """Draw gradient background."""
        if not hasattr(self, '_bg_cache'):
            self._bg_cache = pygame.Surface((Theme.WIDTH, Theme.HEIGHT))
            for y in range(Theme.HEIGHT):
                t = y / Theme.HEIGHT
                color = tuple(
                    int(Theme.BG_TOP[i] * (1 - t) + Theme.BG_BOT[i] * t)
                    for i in range(3)
                )
                pygame.draw.line(self._bg_cache, color, (0, y), (Theme.WIDTH, y))
        self.screen.blit(self._bg_cache, (0, 0))

    def _draw_hud(self):
        """Draw HUD with score and progress."""
        hud_rect = pygame.Rect(0, 0, Theme.WIDTH, 60)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud_rect)

        # Progress
        progress_text = f"Riddle {self.riddles_attempted}/{len(self.riddles)}"
        progress_surf = self.fonts["hud"].render(progress_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(progress_surf, (20, 18))

        # Score
        score_text = f"Solved: {self.riddles_solved}"
        score_surf = self.fonts["hud"].render(score_text, True, Theme.SUCCESS)
        score_rect = score_surf.get_rect(center=(Theme.WIDTH // 2, 30))
        self.screen.blit(score_surf, score_rect)

        # Stars
        stars_text = f"⭐ {self.total_stars}"
        stars_surf = self.fonts["hud"].render(stars_text, True, Theme.GOLD)
        stars_rect = stars_surf.get_rect(right=Theme.WIDTH - 20, centery=30)
        self.screen.blit(stars_surf, stars_rect)

    def _draw_mystery_silhouette(self):
        """Draw mystery object as dark silhouette."""
        silhouette_rect = pygame.Rect(Theme.WIDTH // 2 - 100, 100, 200, 150)
        pygame.draw.rect(self.screen, (40, 30, 50), silhouette_rect, border_radius=20)
        pygame.draw.rect(self.screen, (80, 60, 100), silhouette_rect, 3, border_radius=20)

        # Question mark
        q_surf = self.fonts["huge"].render("?", True, (100, 80, 120))
        q_rect = q_surf.get_rect(center=silhouette_rect.center)
        self.screen.blit(q_surf, q_rect)

    def _draw_clue_buttons(self):
        """Draw clue buttons."""
        for clue_type, button in self.clue_buttons.items():
            rect = button["rect"]
            
            if button["revealed"]:
                bg_color = Theme.CLUE_REVEALED
                text_color = Theme.TEXT_PRIMARY
            elif button["hover"]:
                bg_color = Theme.CARD_HOVER
                text_color = Theme.TEXT_PRIMARY
            else:
                bg_color = Theme.CLUE_BUTTON
                text_color = Theme.TEXT_SECONDARY

            # Draw button
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=10)
            border_width = 3 if button["hover"] else 2
            pygame.draw.rect(self.screen, Theme.CARD_BORDER, rect, border_width, border_radius=10)

            # Draw label
            label = clue_type.capitalize()
            text_surf = self.fonts["body"].render(label, True, text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)

    def _draw_revealed_clues(self):
        """Draw revealed clue texts."""
        y = 390
        for clue_type in ["habitat", "sound", "feature"]:
            if clue_type in self.current_riddle.clues_revealed:
                clue_text = self.current_riddle.clues[clue_type]
                text_surf = self.fonts["small"].render(f"• {clue_text}", True, Theme.TEXT_SECONDARY)
                text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
                self.screen.blit(text_surf, text_rect)
                y += 30

    def _draw_answer_cards(self):
        """Draw answer option cards."""
        for card in self.answer_cards:
            card.draw(self.screen, self.fonts)

    def _draw_ready_screen(self):
        """Draw start screen with instructions."""
        self._draw_background()

        # Title
        title_surf = self.fonts["huge"].render("Who's That?", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)

        # Instructions
        instructions = [
            "Reveal clues to identify the mystery object!",
            "Use fewer clues to earn more stars.",
            "Can you solve all 20 riddles?"
        ]
        
        y = 320
        for line in instructions:
            text_surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 50

        # Starting message
        start_surf = self.fonts["body"].render("Starting...", True, Theme.TEXT_MUTED)
        start_rect = start_surf.get_rect(center=(Theme.WIDTH // 2, 550))
        self.screen.blit(start_surf, start_rect)

    def _draw_feedback_screen(self):
        """Draw feedback screen after answer."""
        self._draw_background()
        self._draw_hud()

        # Feedback message
        color = Theme.SUCCESS if self.feedback_correct else Theme.DANGER
        msg_surf = self.fonts["title"].render(self.feedback_message, True, color)
        msg_rect = msg_surf.get_rect(center=(Theme.WIDTH // 2, 250))
        self.screen.blit(msg_surf, msg_rect)

        # Show image or fallback text
        answer_image = self._get_image(self.current_riddle.answer, "large")
        if answer_image:
            img_rect = answer_image.get_rect(center=(Theme.WIDTH // 2, 370))
            self.screen.blit(answer_image, img_rect)
        else:
            # Fallback: show answer text large
            text_surf = self.fonts["huge"].render(self.current_riddle.answer, True, Theme.TEXT_PRIMARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, 370))
            self.screen.blit(text_surf, text_rect)

        # Stars earned
        if self.stars_earned > 0:
            stars_text = "⭐" * self.stars_earned
            stars_surf = self.fonts["huge"].render(stars_text, True, Theme.GOLD)
            stars_rect = stars_surf.get_rect(center=(Theme.WIDTH // 2, 450))
            self.screen.blit(stars_surf, stars_rect)

    def _draw_game_over(self):
        """Draw game over screen with statistics."""
        self._draw_background()

        # Title
        title_surf = self.fonts["huge"].render("Game Complete!", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 120))
        self.screen.blit(title_surf, title_rect)

        # Calculate metrics
        avg_clues = self.total_clues_used / self.riddles_attempted if self.riddles_attempted > 0 else 0
        accuracy = (self.riddles_solved / self.riddles_attempted * 100) if self.riddles_attempted > 0 else 0

        # Stats
        stats = [
            f"Riddles Solved: {self.riddles_solved}/{self.riddles_attempted}",
            f"Total Stars: ⭐ {self.total_stars}",
            f"Average Clues Used: {avg_clues:.1f}",
            f"Accuracy: {accuracy:.1f}%"
        ]

        y = 260
        for stat in stats:
            text_surf = self.fonts["subtitle"].render(stat, True, Theme.TEXT_PRIMARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 60

        # Exit message
        exit_surf = self.fonts["body"].render("Press ESC to exit", True, Theme.TEXT_MUTED)
        exit_rect = exit_surf.get_rect(center=(Theme.WIDTH // 2, 600))
        self.screen.blit(exit_surf, exit_rect)

    def _process_cv_input(self, dt: float):
        """Process CV hand tracking input for answer and clue selection."""
        if not self.cv_available or self.cv_detector is None:
            return

        self.cv_detector.update()

        # Update cooldown
        if self._cv_select_cooldown > 0:
            self._cv_select_cooldown -= dt

        if self.state == self.STATE_PLAYING and self._cv_select_cooldown <= 0:
            cursor = self.cv_detector.get_cursor()

            # Update hover states from hand cursor
            if cursor is not None:
                for card in self.answer_cards:
                    if card.enabled:
                        card.hover = card.rect.collidepoint(cursor)

                for button in self.clue_buttons.values():
                    if not button["revealed"]:
                        button["hover"] = button["rect"].collidepoint(cursor)

            # Check pinch selection on answer cards
            if self.cv_detector.is_selecting() and cursor is not None:
                answer_rects = [card.rect for card in self.answer_cards if card.enabled]
                selected = self.cv_detector.check_selection(answer_rects)
                if selected >= 0:
                    # Map back to the actual card
                    enabled_cards = [c for c in self.answer_cards if c.enabled]
                    if selected < len(enabled_cards):
                        self.handle_answer_click(enabled_cards[selected].rect.center)
                        self._cv_select_cooldown = 1.5
                        return

                # Check pinch selection on clue buttons
                for clue_type, button in self.clue_buttons.items():
                    if not button["revealed"] and button["rect"].collidepoint(cursor):
                        self.handle_clue_click(cursor)
                        self._cv_select_cooldown = 1.0
                        return

    def run(self) -> dict:
        """Execute game loop and return metrics."""
        self._init_pygame()

        try:
            while self.running:
                dt = self.clock.tick(Theme.FPS) / 1000.0

                # Handle events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.running = False
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_clue_click(event.pos)
                        self.handle_answer_click(event.pos)

                # Process CV hand tracking input
                self._process_cv_input(dt)

                # Update
                self._update(dt)

                # Draw
                if self.state == self.STATE_READY:
                    self._draw_ready_screen()
                elif self.state == self.STATE_GAME_OVER:
                    self._draw_game_over()
                elif self.state == self.STATE_FEEDBACK:
                    self._draw_feedback_screen()
                else:  # PLAYING
                    self._draw_background()
                    self._draw_hud()
                    self._draw_mystery_silhouette()
                    self._draw_clue_buttons()
                    self._draw_revealed_clues()
                    self._draw_answer_cards()

                # Draw CV cursor overlay
                if self.cv_available and self.cv_detector:
                    self.cv_detector.draw_cursor_on_surface(self.screen)
                    self.cv_detector.draw_no_hand_warning(self.screen)

                pygame.display.flip()
        finally:
            # Ensure camera is released
            self._stop_cv_detector()

        # Calculate final metrics
        avg_clues = self.total_clues_used / self.riddles_attempted if self.riddles_attempted > 0 else 0
        accuracy = (self.riddles_solved / self.riddles_attempted * 100) if self.riddles_attempted > 0 else 0

        pygame.quit()

        return {
            "riddles_solved": self.riddles_solved,
            "riddles_attempted": self.riddles_attempted,
            "avg_clues_used": round(avg_clues, 2),
            "accuracy": round(accuracy, 1),
            "total_stars": self.total_stars,
            "input_mode": "cv_hand_tracking" if self.cv_available else "mouse",
        }


def run(child_id: str = "") -> dict:
    """Entry point for Who's That? module.
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    game = WhosThatGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print("\n=== Who's That? Results ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
