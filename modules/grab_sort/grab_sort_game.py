"""
Grab & Sort Game Module — Drag-and-Drop Classification Game
============================================================
Educational game where children sort objects into category bins,
developing fine motor skills and classification reasoning.

Features:
- Mouse input (default)
- Camera/hand tracking (optional, auto-detected)
- Text-to-speech feedback (optional)
- API integration with offline fallback
- 10 rounds with category rotation

Usage:
    from modules.grab_sort.grab_sort_game import run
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

# Path to external JSON data
DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "assets", "data"
)


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 30  # Lower FPS for camera mode compatibility

    # Backgrounds
    BG_TOP = (30, 50, 80)
    BG_BOT = (50, 80, 120)

    # UI Colors
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 200, 230)
    TEXT_MUTED = (120, 140, 170)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (40, 60, 95)

    # Object and Bin Colors
    OBJECT_BORDER = (255, 255, 255)
    BIN_BORDER = (200, 200, 200)
    BIN_CORRECT = (100, 220, 150)
    BIN_WRONG = (255, 100, 120)

    # Hand tracking
    HAND_COLOR = (100, 200, 255)
    PINCH_THRESHOLD = 60

    # Fonts
    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


# ─── CATEGORY DATA ────────────────────────────────────────
# Category rotation order for multi-round gameplay
CATEGORY_ORDER = ["colors", "animals", "fruits", "vegetables"]



# ─── SORTABLE OBJECT CLASS ────────────────────────────────
class SortableObject:
    """Represents a draggable object with category."""

    def __init__(self, name: str, category: str, color: Tuple[int, int, int], position: Tuple[int, int]):
        self.name = name
        self.category = category
        self.color = color
        self.spawn_pos = position
        self.position = list(position)
        self.rect = pygame.Rect(position[0] - 60, position[1] - 40, 120, 80)
        self.dragging = False
        self.correctly_placed = False
        self.hover = False

    def update_position(self, pos: Tuple[int, int]) -> None:
        """Update object position during drag."""
        self.position = list(pos)
        self.rect.center = pos

    def check_collision(self, bin_rect: pygame.Rect) -> bool:
        """Check if object overlaps with a bin."""
        return self.rect.colliderect(bin_rect)

    def reset_position(self) -> None:
        """Return object to spawn position."""
        self.position = list(self.spawn_pos)
        self.rect.center = self.spawn_pos

    def draw(self, surface: pygame.Surface, fonts: dict):
        """Draw the object."""
        # Draw object body
        pygame.draw.rect(surface, self.color, self.rect, border_radius=12)
        
        # Draw border (thicker if hovering)
        border_width = 4 if self.hover or self.dragging else 2
        pygame.draw.rect(surface, Theme.OBJECT_BORDER, self.rect, border_width, border_radius=12)

        # Draw name text
        text_surf = fonts["body"].render(self.name, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


# ─── CATEGORY BIN CLASS ───────────────────────────────────
class CategoryBin:
    """Represents a target bin for sorting."""

    def __init__(self, category: str, rect: pygame.Rect, color: Tuple[int, int, int]):
        self.category = category
        self.rect = rect
        self.color = color
        self.flash_timer = 0.0
        self.flash_color = None
        self.shake_offset = 0.0
        self.shake_timer = 0.0

    def accepts(self, obj: SortableObject) -> bool:
        """Check if object belongs in this bin."""
        return obj.category == self.category

    def animate_feedback(self, correct: bool) -> None:
        """Show visual feedback (green flash / red shake)."""
        if correct:
            self.flash_timer = 0.5
            self.flash_color = Theme.BIN_CORRECT
        else:
            self.shake_timer = 0.3
            self.flash_timer = 0.5
            self.flash_color = Theme.BIN_WRONG

    def update(self, dt: float):
        """Update animations."""
        if self.flash_timer > 0:
            self.flash_timer = max(0, self.flash_timer - dt)
        
        if self.shake_timer > 0:
            self.shake_timer = max(0, self.shake_timer - dt)
            self.shake_offset = math.sin(self.shake_timer * 40) * 10
        else:
            self.shake_offset = 0

    def draw(self, surface: pygame.Surface, fonts: dict):
        """Draw the bin."""
        # Apply shake offset
        draw_rect = self.rect.copy()
        draw_rect.x += int(self.shake_offset)

        # Determine color
        if self.flash_timer > 0 and self.flash_color:
            alpha = self.flash_timer / 0.5
            color = tuple(
                int(self.color[i] * (1 - alpha) + self.flash_color[i] * alpha)
                for i in range(3)
            )
        else:
            color = self.color

        # Draw bin body
        pygame.draw.rect(surface, color, draw_rect, border_radius=16)
        pygame.draw.rect(surface, Theme.BIN_BORDER, draw_rect, 3, border_radius=16)

        # Draw category label
        text_surf = fonts["subtitle"].render(self.category, True, Theme.TEXT_PRIMARY)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        surface.blit(text_surf, text_rect)


# ─── MAIN GAME ─────────────────────────────────────────────
class GrabSortGame(GameAPIIntegration):
    """Main game controller for drag-and-drop sorting."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_FEEDBACK = "feedback"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        # Initialize parent GameAPIIntegration
        super().__init__(
            child_id=child_id,
            module_name="grab_sort",
            category="colors"  # Default category, can be changed per round
        )
        
        self.state = self.STATE_READY
        self.running = True

        # Try to initialize camera/hand tracking via CameraManager
        self.camera_mode = False
        self.camera = None
        self.cam_manager = None
        self.detector = None
        self.hand_cursor = None
        self.is_pinching = False
        self.was_pinching = False

        # Camera overlay state (picture-in-picture rendered inside Pygame)
        self._cam_surface = None       # Pygame surface of camera feed
        self._cam_pip_size = (240, 180) # PiP dimensions (w, h)
        self._cam_pip_pos = (10, 70)    # PiP position (below HUD)
        self._hand_smoothed = None      # Smoothed hand position for cursor
        self._hand_smooth_factor = 0.4  # Lower = smoother, higher = snappier

        if CAMERA_AVAILABLE:
            try:
                from core.camera_manager import CameraManager
                self.cam_manager = CameraManager.get_instance(
                    camera_id=0, width=640, height=480
                )
                if self.cam_manager.is_opened():
                    self.camera = True  # flag for compatibility checks
                    self.detector = HandDetector(detectionCon=0.7, maxHands=1)
                    self.camera_mode = True
                    print("[GrabSort] Camera mode enabled via CameraManager")
                else:
                    self.cam_manager = None
                    print("[GrabSort] Camera not available - using mouse mode")
            except Exception as e:
                self.camera = None
                self.cam_manager = None
                self.camera_mode = False
                print(f"[GrabSort] Camera init failed - using mouse mode: {e}")
        else:
            print("[GrabSort] Camera libraries not available - using mouse mode")

        # TTS
        self.tts = None
        if TTS_AVAILABLE:
            try:
                self.tts = pyttsx3.init()
                self.tts.setProperty("rate", 145)
                print("[GrabSort] Text-to-speech enabled")
            except Exception as e:
                print(f"[GrabSort] TTS init failed: {e}")

        # RecommendationsUI will be initialized in _init_pygame() when screen is available
        self.recommendations_ui = None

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

    def _init_pygame(self):
        """Initialize Pygame window and resources."""
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        
        # Set title based on mode
        title = "🎯 Grab & Sort (Camera Mode)" if self.camera_mode else "🎯 Grab & Sort (Mouse Mode)"
        pygame.display.set_caption(title)
        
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
            "header": pygame.font.SysFont(family, 36),
        }
        
        # Initialize recommendations UI
        from core.recommendations_ui import RecommendationsUI
        self.recommendations_ui = RecommendationsUI(self.screen, self.fonts)

    def _speak(self, text: str):
        """Speak text using TTS if available."""
        if self.tts:
            try:
                self.tts.say(text)
                self.tts.runAndWait()
            except:
                pass

    def _process_hand_tracking(self):
        """Process camera frame, detect hand gestures, and update PiP overlay."""
        if not self.camera_mode or not self.cam_manager:
            return

        frame = self.cam_manager.get_frame()
        if frame is None:
            return

        # Flip frame for mirror effect
        frame = cv2.flip(frame, 1)
        cam_h, cam_w = frame.shape[:2]

        # Detect hands
        hands, frame = self.detector.findHands(frame, flipType=False)

        if hands:
            hand = hands[0]
            lmList = hand['lmList']

            # Get index finger tip position
            index_tip = lmList[8][:2]

            # Map camera coordinates to game coordinates
            raw_x = int(index_tip[0] * Theme.WIDTH / cam_w)
            raw_y = int(index_tip[1] * Theme.HEIGHT / cam_h)

            # Smooth the cursor to reduce jitter
            if self._hand_smoothed is None:
                self._hand_smoothed = (raw_x, raw_y)
            else:
                sf = self._hand_smooth_factor
                self._hand_smoothed = (
                    int(self._hand_smoothed[0] * (1 - sf) + raw_x * sf),
                    int(self._hand_smoothed[1] * (1 - sf) + raw_y * sf),
                )
            self.hand_cursor = self._hand_smoothed

            # Detect pinch gesture (distance between index and thumb)
            try:
                # cvzone >= 1.6: findDistance(p1, p2) — no img/draw params
                length, info, _ = self.detector.findDistance(lmList[8][:2], lmList[4][:2])
            except TypeError:
                # Older cvzone: findDistance(p1, p2, img)
                length, _, _ = self.detector.findDistance(lmList[8], lmList[4], frame)
            self.is_pinching = length < Theme.PINCH_THRESHOLD

            # Handle pinch start (grab)
            if self.is_pinching and not self.was_pinching:
                self.start_drag(self.hand_cursor)

            # Handle pinch end (release)
            elif not self.is_pinching and self.was_pinching:
                self.end_drag(self.hand_cursor)

            # Update dragged object position
            elif self.is_pinching and self.dragged_object:
                self.update_drag(self.hand_cursor)

            self.was_pinching = self.is_pinching
        else:
            self.hand_cursor = None
            self.is_pinching = False
            self._hand_smoothed = None

        # Convert camera frame to Pygame surface for PiP overlay
        try:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pip_w, pip_h = self._cam_pip_size
            frame_small = cv2.resize(frame_rgb, (pip_w, pip_h))
            # transpose returns a non-contiguous view — must copy for surfarray
            frame_transposed = np.ascontiguousarray(
                np.transpose(frame_small, (1, 0, 2))
            )
            self._cam_surface = pygame.surfarray.make_surface(frame_transposed)
        except Exception:
            # Fallback: use pygame.image.frombuffer (slower but more compatible)
            try:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pip_w, pip_h = self._cam_pip_size
                frame_small = cv2.resize(frame_rgb, (pip_w, pip_h))
                self._cam_surface = pygame.image.frombuffer(
                    frame_small.tobytes(), (pip_w, pip_h), "RGB"
                )
            except Exception as e2:
                if not hasattr(self, '_cam_err_logged'):
                    print(f"[GrabSort] Camera frame conversion failed: {e2}")
                    self._cam_err_logged = True

    def _draw_camera_overlay(self):
        """Draw the camera PiP overlay in the corner of the game screen."""
        if not self.camera_mode or self._cam_surface is None:
            return

        pip_x, pip_y = self._cam_pip_pos
        pip_w, pip_h = self._cam_pip_size

        # Semi-transparent background panel
        panel = pygame.Surface((pip_w + 8, pip_h + 8), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 140))
        self.screen.blit(panel, (pip_x - 4, pip_y - 4))

        # Camera feed
        self.screen.blit(self._cam_surface, (pip_x, pip_y))

        # Border
        border_color = Theme.SUCCESS if self.is_pinching else Theme.HAND_COLOR
        pygame.draw.rect(
            self.screen, border_color,
            (pip_x - 2, pip_y - 2, pip_w + 4, pip_h + 4), 2
        )

        # "LIVE" badge
        badge_surf = pygame.Surface((40, 16), pygame.SRCALPHA)
        badge_surf.fill((220, 50, 50, 200))
        self.screen.blit(badge_surf, (pip_x + 4, pip_y + 4))
        live_text = self.fonts["small"].render("LIVE", True, (255, 255, 255))
        self.screen.blit(live_text, (pip_x + 8, pip_y + 2))

        # Pinch status label
        if self.is_pinching:
            status = self.fonts["small"].render("GRABBING", True, Theme.SUCCESS)
        elif self.hand_cursor:
            status = self.fonts["small"].render("OPEN HAND", True, Theme.HAND_COLOR)
        else:
            status = self.fonts["small"].render("No Hand", True, Theme.TEXT_MUTED)
        self.screen.blit(status, (pip_x + 4, pip_y + pip_h - 18))

    def _draw_hand_cursor(self):
        """Draw a visual hand cursor on the game screen."""
        if not self.camera_mode or not self.hand_cursor:
            return

        cx, cy = self.hand_cursor
        t = time.time()

        if self.is_pinching:
            # Pinching: solid filled circle (grabbing)
            radius = 18
            pygame.draw.circle(self.screen, (*Theme.SUCCESS, ), (cx, cy), radius)
            pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), radius, 3)
            # Inner dot
            pygame.draw.circle(self.screen, (255, 255, 255), (cx, cy), 4)
        else:
            # Open hand: pulsing ring (ready to grab)
            pulse = int(4 * math.sin(t * 5))
            radius = 22 + pulse
            # Outer ring
            glow = pygame.Surface((radius * 2 + 10, radius * 2 + 10), pygame.SRCALPHA)
            pygame.draw.circle(
                glow, (*Theme.HAND_COLOR, 60),
                (radius + 5, radius + 5), radius + 4
            )
            self.screen.blit(glow, (cx - radius - 5, cy - radius - 5))
            # Main ring
            pygame.draw.circle(self.screen, Theme.HAND_COLOR, (cx, cy), radius, 3)
            # Crosshair lines
            line_len = 8
            pygame.draw.line(self.screen, Theme.HAND_COLOR, (cx - line_len, cy), (cx + line_len, cy), 2)
            pygame.draw.line(self.screen, Theme.HAND_COLOR, (cx, cy - line_len), (cx, cy + line_len), 2)

    def _load_category_data(self, category_name: str) -> Dict:
        """Load category data from sorting-specific JSON files.
        
        Args:
            category_name: Name of the category to load
            
        Returns:
            Dictionary with 'bins' and 'objects' keys
        """
        # Update the category for API integration
        self.category = category_name
        
        # Load sorting questions from local JSON files
        # These are different from the multiple-choice questions used by Ball Tracking
        sorting_file = os.path.join(DATA_DIR, f"sorting_{category_name}.json")
        
        try:
            with open(sorting_file, 'r') as f:
                questions = json.load(f)
            
            # Transform questions to category data format
            if questions and len(questions) > 0:
                return self._transform_questions_to_category_data(questions, category_name)
        except FileNotFoundError:
            print(f"[GrabSort] Warning: Sorting file not found: {sorting_file}")
        except json.JSONDecodeError:
            print(f"[GrabSort] Warning: Invalid JSON in {sorting_file}")
        
        # If no questions loaded, return empty structure with default bins
        print(f"[GrabSort] Warning: No questions loaded for {category_name}, using empty structure")
        return {
            "bins": ["Category A", "Category B"],
            "objects": []
        }
    
    def _transform_questions_to_category_data(self, questions: List[Dict], category_name: str) -> Dict:
        """Transform sorting question format to game category data format.
        
        Args:
            questions: List of sorting question dictionaries
            category_name: Name of the category
            
        Returns:
            Dictionary with 'bins' and 'objects' keys in game format
        """
        # Extract unique bins from questions
        bins_set = set()
        objects_list = []
        
        for question in questions:
            if "options" in question and "correct_option" in question:
                correct_idx = question["correct_option"]
                if 0 <= correct_idx < len(question["options"]):
                    correct_option = question["options"][correct_idx]
                    
                    # Extract bin name (the correct answer text)
                    bin_name = correct_option.get("text", "")
                    if bin_name:
                        bins_set.add(bin_name)
                    
                    # Extract object name from question text
                    # Format: "Sort ITEM" or "Sort ITEM NAME"
                    question_text = question.get("question_text", "")
                    
                    # Parse the question text to extract the item name
                    if "Sort " in question_text:
                        # Remove "Sort " prefix to get the item name
                        object_name = question_text.replace("Sort ", "").strip()
                    else:
                        # Fallback: use the bin name as object name
                        object_name = bin_name
                    
                    # Get color from the correct option (convert BGR to RGB)
                    color = correct_option.get("color", [128, 128, 128])
                    # Colors are stored in RGB format in the new sorting files
                    if len(color) == 3:
                        color_rgb = tuple(color)
                    else:
                        color_rgb = (128, 128, 128)
                    
                    objects_list.append((object_name, bin_name, color_rgb))
        
        # Convert bins set to sorted list
        bins_list = sorted(list(bins_set))
        
        # Validate we have enough data
        if len(bins_list) == 0 or len(objects_list) == 0:
            print(f"[GrabSort] Warning: Insufficient data from questions")
            return {
                "bins": ["Category A", "Category B"],
                "objects": []
            }
        
        return {
            "bins": bins_list,
            "objects": objects_list
        }

    def setup_round(self) -> None:
        """Create a new sorting round with objects and bins."""
        self.round_number += 1
        
        # Select category (rotate through categories)
        category_name = CATEGORY_ORDER[(self.round_number - 1) % len(CATEGORY_ORDER)]
        
        # Load questions from API with automatic fallback to local JSON
        category_data = self._load_category_data(category_name)

        # Create bins (2-3 bins at bottom)
        bin_categories = category_data["bins"]
        num_bins = len(bin_categories)
        bin_width = 200
        bin_height = 120
        bin_spacing = (Theme.WIDTH - num_bins * bin_width) // (num_bins + 1)
        
        self.bins = []
        for i, cat in enumerate(bin_categories):
            x = bin_spacing + i * (bin_width + bin_spacing)
            y = Theme.HEIGHT - 180
            rect = pygame.Rect(x, y, bin_width, bin_height)
            color = (80, 100, 140)
            self.bins.append(CategoryBin(cat, rect, color))

        # Create 3 objects at top
        available_objects = category_data["objects"].copy()
        random.shuffle(available_objects)
        selected_objects = available_objects[:3]

        # Ensure each object matches at least one bin (correctness property P2)
        # This is guaranteed by the category data structure

        self.objects = []
        obj_spacing = Theme.WIDTH // 4
        for i, (name, cat, color) in enumerate(selected_objects):
            x = obj_spacing + i * obj_spacing
            y = 120
            obj = SortableObject(name, cat, color, (x, y))
            self.objects.append(obj)

        self.round_start_time = time.time()


    def start_drag(self, pos: Tuple[int, int]) -> None:
        """Detect object click and begin dragging."""
        if self.state != self.STATE_PLAYING:
            return

        for obj in self.objects:
            if not obj.correctly_placed and obj.rect.collidepoint(pos):
                obj.dragging = True
                self.dragged_object = obj
                break

    def update_drag(self, pos: Tuple[int, int]) -> None:
        """Move object with mouse cursor."""
        if self.dragged_object:
            self.dragged_object.update_position(pos)

    def end_drag(self, pos: Tuple[int, int]) -> Dict:
        """Check bin collision and validate placement."""
        if not self.dragged_object:
            return {"placed": False, "correct": False}

        obj = self.dragged_object
        obj.dragging = False
        
        # Check collision with bins
        placed_in_bin: Optional[CategoryBin] = None
        for bin in self.bins:
            if obj.check_collision(bin.rect):
                placed_in_bin = bin
                break

        if placed_in_bin:
            # Object was dropped in a bin
            self.objects_sorted += 1
            
            if placed_in_bin.accepts(obj):
                # Correct placement
                obj.correctly_placed = True
                placed_in_bin.animate_feedback(True)
                self.correct += 1
                self._speak("Well done!")
                self.dragged_object = None
                
                # Check if round complete
                if all(o.correctly_placed for o in self.objects):
                    round_time = time.time() - self.round_start_time
                    self.round_times.append(round_time)
                    self.state = self.STATE_FEEDBACK
                    self.feedback_timer = 1.5
                
                return {"placed": True, "correct": True}
            else:
                # Wrong bin
                obj.reset_position()
                placed_in_bin.animate_feedback(False)
                self.wrong_bins += 1
                self._speak("Try again!")
                self.dragged_object = None
                return {"placed": True, "correct": False}
        else:
            # Dropped outside bins - return to spawn
            obj.reset_position()
            self.dragged_object = None
            return {"placed": False, "correct": False}

    def _update(self, dt: float):
        """Update game state."""
        # Update bins
        for bin in self.bins:
            bin.update(dt)

        # Update hover states
        cursor_pos = self.hand_cursor if self.camera_mode and self.hand_cursor else pygame.mouse.get_pos()
        for obj in self.objects:
            if not obj.correctly_placed and not obj.dragging:
                obj.hover = obj.rect.collidepoint(cursor_pos)

        # State-specific updates
        if self.state == self.STATE_READY:
            self.ready_timer -= dt
            if self.ready_timer <= 0:
                self.state = self.STATE_PLAYING
                self.setup_round()
                self.start_time = time.time()

        elif self.state == self.STATE_FEEDBACK:
            self.feedback_timer -= dt
            if self.feedback_timer <= 0:
                if self.round_number >= 10:
                    self.state = self.STATE_GAME_OVER
                else:
                    self.setup_round()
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

        # Round number
        round_text = f"Round {self.round_number}/10"
        round_surf = self.fonts["hud"].render(round_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(round_surf, (20, 18))

        # Score
        score_text = f"Correct: {self.correct}/{self.objects_sorted}"
        score_surf = self.fonts["hud"].render(score_text, True, Theme.SUCCESS)
        score_rect = score_surf.get_rect(center=(Theme.WIDTH // 2, 30))
        self.screen.blit(score_surf, score_rect)

        # Wrong attempts
        wrong_text = f"Wrong: {self.wrong_bins}"
        wrong_surf = self.fonts["hud"].render(wrong_text, True, Theme.DANGER)
        wrong_rect = wrong_surf.get_rect(right=Theme.WIDTH - 20, centery=30)
        self.screen.blit(wrong_surf, wrong_rect)

    def _draw_ready_screen(self):
        """Draw start screen with instructions."""
        self._draw_background()

        # Title
        title_surf = self.fonts["huge"].render("Grab & Sort", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)

        # Instructions
        instructions = [
            "Drag objects into the correct bins!",
            "Match colors, animals, shapes, and food groups.",
            "Complete 10 rounds to finish the game."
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

    def _draw_game_over(self):
        """Draw game over screen with statistics."""
        self._draw_background()

        # Title
        title_surf = self.fonts["huge"].render("Game Complete!", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 150))
        self.screen.blit(title_surf, title_rect)

        # Calculate metrics
        accuracy = (self.correct / self.objects_sorted * 100) if self.objects_sorted > 0 else 0
        avg_time = sum(self.round_times) / len(self.round_times) if self.round_times else 0

        # Stats
        stats = [
            f"Objects Sorted: {self.objects_sorted}",
            f"Correct: {self.correct}",
            f"Wrong Bins: {self.wrong_bins}",
            f"Accuracy: {accuracy:.1f}%",
            f"Avg Time per Round: {avg_time:.1f}s"
        ]

        y = 280
        for stat in stats:
            text_surf = self.fonts["subtitle"].render(stat, True, Theme.TEXT_PRIMARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 50

        # Exit message
        exit_surf = self.fonts["body"].render("Press ESC to exit", True, Theme.TEXT_MUTED)
        exit_rect = exit_surf.get_rect(center=(Theme.WIDTH // 2, 600))
        self.screen.blit(exit_surf, exit_rect)
    
    def _show_recommendations_screen(self, recommendations: Dict) -> None:
        """Display AI recommendations after game over.
        
        Args:
            recommendations: Dictionary containing AI recommendations
        """
        if not self.recommendations_ui:
            return

        # Draw background
        self._draw_background()
        
        # Draw title
        title_surf = self.fonts["huge"].render("AI Recommendations", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 100))
        self.screen.blit(title_surf, title_rect)
        
        # Render recommendations panel
        panel_x = (Theme.WIDTH - 600) // 2
        panel_y = 200
        self.recommendations_ui.render(recommendations, position=(panel_x, panel_y))
        
        # Draw continue message
        continue_surf = self.fonts["body"].render("Press any key to continue...", True, Theme.TEXT_MUTED)
        continue_rect = continue_surf.get_rect(center=(Theme.WIDTH // 2, 650))
        self.screen.blit(continue_surf, continue_rect)
        
        pygame.display.flip()
        
        # Wait for user input
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.running = False
                elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    waiting = False
            
            self.clock.tick(30)

    def run(self) -> dict:
        """Execute game loop and return metrics."""
        self._init_pygame()

        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                elif not self.camera_mode:  # Mouse events only if not in camera mode
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.start_drag(event.pos)
                    elif event.type == pygame.MOUSEBUTTONUP:
                        self.end_drag(event.pos)
                    elif event.type == pygame.MOUSEMOTION:
                        self.update_drag(event.pos)

            # Camera mode input processing
            if self.camera_mode and CAMERA_AVAILABLE:
                self._process_hand_tracking()

            # Mouse mode - update dragged object position
            if not self.camera_mode and self.dragged_object:
                self.update_drag(pygame.mouse.get_pos())

            # Update
            self._update(dt)

            # Draw
            if self.state == self.STATE_READY:
                self._draw_ready_screen()
            elif self.state == self.STATE_GAME_OVER:
                self._draw_game_over()
            else:
                self._draw_background()
                self._draw_hud()

                # Draw bins
                for bin in self.bins:
                    bin.draw(self.screen, self.fonts)

                # Draw objects
                for obj in self.objects:
                    if not obj.correctly_placed:
                        obj.draw(self.screen, self.fonts)

            # Camera overlays (drawn on top of everything)
            if self.camera_mode:
                self._draw_camera_overlay()
                self._draw_hand_cursor()

            pygame.display.flip()

        # Cleanup resources
        if self.cam_manager and CAMERA_AVAILABLE:
            try:
                from core.camera_manager import CameraManager
                CameraManager.reset_instance()
            except:
                pass
        self._cam_surface = None
        
        # Calculate final metrics
        accuracy = (self.correct / self.objects_sorted * 100) if self.objects_sorted > 0 else 0
        avg_time = sum(self.round_times) / len(self.round_times) if self.round_times else 0
        total_duration = time.time() - self.start_time if self.start_time > 0 else 0

        # Get and display AI recommendations if API is available
        if self.is_api_available():
            recommendations = self.get_recommendations()
            if recommendations:
                self._show_recommendations_screen(recommendations)

        pygame.quit()

        # Prepare metrics dictionary
        metrics = {
            "score": self.correct,
            "accuracy": round(accuracy / 100, 2),  # Convert to 0.0-1.0 range
            "duration": round(total_duration, 2),
            "category": self.category,
            "difficulty": "medium",
            "metrics": {
                "objects_sorted": self.objects_sorted,
                "correct": self.correct,
                "wrong_bins": self.wrong_bins,
                "avg_time": round(avg_time, 2),
                "rounds_completed": self.round_number
            }
        }

        # Save session to API asynchronously with offline fallback
        def on_save_complete(result):
            """Callback invoked when session save completes."""
            if result:
                print("[GrabSort] Session saved to cloud")
            else:
                print("[GrabSort] Session saved locally (offline mode)")
        
        self.save_session_async(metrics, callback=on_save_complete)

        # Return metrics for backward compatibility
        return metrics


def run(child_id: str = "") -> dict:
    """Entry point for Grab & Sort module.
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    game = GrabSortGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print("\n=== Grab & Sort Results ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
