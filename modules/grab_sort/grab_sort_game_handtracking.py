"""
Grab & Sort Game Module — Hand Tracking Version
================================================
Drag-and-drop classification game using OpenCV hand tracking.
Children use hand gestures to sort objects into category bins.

Usage:
    from modules.grab_sort.grab_sort_game_handtracking import run
    metrics = run(child_id="child_001")
"""

import pygame
import sys
import math
import time
import random
from typing import Optional, Dict, List, Tuple

try:
    import cv2
    import numpy as np
    from cvzone.HandTrackingModule import HandDetector
    import cvzone
    CV2_AVAILABLE = True
except ImportError as e:
    # Raise ImportError so launcher can fallback to mouse version
    raise ImportError(f"Hand tracking dependencies not available: {e}") from e


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 30  # Lower FPS for camera mode

    # Backgrounds
    BG_TOP = (30, 50, 80)
    BG_BOT = (50, 80, 120)

    # UI Colors
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 200, 230)
    TEXT_MUTED = (120, 140, 170)
    GOLD = (255, 210, 70)
    SECONDARY = (255, 180, 100)  # Warm orange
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
    PINCH_THRESHOLD = 60  # Distance threshold for pinch gesture

    # Fonts
    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


# ─── CATEGORY DATA ────────────────────────────────────────
CATEGORIES = {
    "colors": {
        "bins": ["Red", "Blue", "Green"],
        "objects": [
            ("Apple", "Red", (220, 60, 60)),
            ("Strawberry", "Red", (230, 80, 80)),
            ("Sky", "Blue", (100, 150, 255)),
            ("Ocean", "Blue", (60, 120, 200)),
            ("Grass", "Green", (100, 200, 120)),
            ("Tree", "Green", (80, 180, 100)),
        ]
    },
    "animals": {
        "bins": ["Animals", "Plants"],
        "objects": [
            ("Cat", "Animals", (255, 160, 100)),
            ("Dog", "Animals", (180, 130, 90)),
            ("Bird", "Animals", (100, 200, 255)),
            ("Flower", "Plants", (255, 180, 200)),
            ("Tree", "Plants", (100, 180, 100)),
            ("Cactus", "Plants", (120, 200, 120)),
        ]
    },
    "shapes": {
        "bins": ["Round", "Pointy"],
        "objects": [
            ("Circle", "Round", (255, 200, 100)),
            ("Ball", "Round", (100, 150, 255)),
            ("Triangle", "Pointy", (255, 100, 150)),
            ("Star", "Pointy", (255, 210, 70)),
            ("Square", "Pointy", (150, 100, 255)),
            ("Diamond", "Pointy", (100, 255, 200)),
        ]
    },
    "food_groups": {
        "bins": ["Fruits", "Vegetables"],
        "objects": [
            ("Apple", "Fruits", (220, 60, 60)),
            ("Banana", "Fruits", (255, 230, 80)),
            ("Orange", "Fruits", (255, 160, 60)),
            ("Carrot", "Vegetables", (255, 140, 60)),
            ("Broccoli", "Vegetables", (100, 180, 100)),
            ("Tomato", "Vegetables", (230, 80, 80)),
        ]
    }
}

CATEGORY_ORDER = ["colors", "animals", "shapes", "food_groups"]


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

    def check_hover(self, cursor_pos: Tuple[int, int]) -> bool:
        """Check if cursor is over this object."""
        return self.rect.collidepoint(cursor_pos)

    def reset_position(self) -> None:
        """Return object to spawn position."""
        self.position = list(self.spawn_pos)
        self.rect.center = self.spawn_pos

    def draw(self, surface: pygame.Surface, fonts: dict):
        """Draw the object."""
        # Draw object body
        pygame.draw.rect(surface, self.color, self.rect, border_radius=12)
        
        # Draw border (thicker if hovering or dragging)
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
class GrabSortGame:
    """Main game controller for hand-tracking drag-and-drop sorting."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_FEEDBACK = "feedback"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Camera and hand tracking
        self.camera = None
        self.detector = None
        self.camera_available = False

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
        self.no_hand_detected = False

    def _init_pygame(self):
        """Initialize Pygame window and resources."""
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("🎯 Grab & Sort (Hand Tracking)")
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
        }

    def _init_camera(self) -> bool:
        """Initialize camera and hand detector."""
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                print("[GrabSort] Failed to open camera")
                return False

            # Set camera resolution
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

            # Initialize hand detector
            self.detector = HandDetector(detectionCon=0.8, maxHands=1)
            
            print("[GrabSort] Camera initialized successfully")
            return True
        except Exception as e:
            print(f"[GrabSort] Camera initialization error: {e}")
            return False

    def setup_round(self) -> None:
        """Create a new sorting round with objects and bins."""
        self.round_number += 1
        
        # Select category (rotate through categories)
        category_name = CATEGORY_ORDER[(self.round_number - 1) % len(CATEGORY_ORDER)]
        category_data = CATEGORIES[category_name]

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

        self.objects = []
        obj_spacing = Theme.WIDTH // 4
        for i, (name, cat, color) in enumerate(selected_objects):
            x = obj_spacing + i * obj_spacing
            y = 120
            obj = SortableObject(name, cat, color, (x, y))
            self.objects.append(obj)

        self.round_start_time = time.time()

    def _process_hand_tracking(self):
        """Process camera frame and detect hand gestures."""
        if not self.camera_available:
            return

        ret, frame = self.camera.read()
        if not ret:
            return

        # Flip frame for mirror effect
        frame = cv2.flip(frame, 1)

        # Detect hands
        hands, frame = self.detector.findHands(frame, flipType=False)

        if hands:
            self.no_hand_detected = False
            hand = hands[0]
            lmList = hand['lmList']

            # Get index finger tip (landmark 8)
            index_tip = lmList[8][:2]  # x, y coordinates
            
            # Scale from camera resolution to game resolution
            cam_w, cam_h = 1280, 720
            game_x = int(index_tip[0] * Theme.WIDTH / cam_w)
            game_y = int(index_tip[1] * Theme.HEIGHT / cam_h)
            self.hand_cursor = (game_x, game_y)

            # Check pinch gesture (distance between index and thumb)
            length, info, frame = self.detector.findDistance(lmList[8], lmList[12], frame)
            self.is_pinching = length < Theme.PINCH_THRESHOLD

            # Add visual feedback on frame
            # Draw cursor position indicator
            cv2.circle(frame, (int(index_tip[0]), int(index_tip[1])), 15, (0, 255, 0) if self.is_pinching else (255, 200, 0), 3)
            
            # Draw pinch status
            status_text = "PINCHING - GRAB!" if self.is_pinching else "Point to Move"
            status_color = (0, 255, 0) if self.is_pinching else (255, 200, 0)
            cv2.putText(frame, status_text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)
            
            # Draw pinch distance
            cv2.putText(frame, f"Distance: {int(length)}px", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Draw threshold indicator
            threshold_text = f"Threshold: {Theme.PINCH_THRESHOLD}px"
            cv2.putText(frame, threshold_text, (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

        else:
            self.no_hand_detected = True
            self.hand_cursor = None
            self.is_pinching = False
            
            # Show "no hand detected" message
            cv2.putText(frame, "NO HAND DETECTED", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(frame, "Show your hand to camera", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Add game state info
        if self.state == self.STATE_PLAYING:
            state_text = f"Round {self.round_number}/10"
            cv2.putText(frame, state_text, (20, frame.shape[0] - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            score_text = f"Correct: {self.correct}/{self.objects_sorted}"
            cv2.putText(frame, score_text, (20, frame.shape[0] - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 220, 150), 2)

        # Display the frame in OpenCV window
        cv2.imshow("Hand Tracking - Grab & Sort", frame)

    def start_drag(self, pos: Tuple[int, int]) -> None:
        """Detect object hover and begin dragging on pinch."""
        if self.state != self.STATE_PLAYING:
            return

        for obj in self.objects:
            if not obj.correctly_placed and obj.check_hover(pos):
                obj.dragging = True
                self.dragged_object = obj
                break

    def update_drag(self, pos: Tuple[int, int]) -> None:
        """Move object with hand cursor."""
        if self.dragged_object:
            self.dragged_object.update_position(pos)

    def end_drag(self, pos: Tuple[int, int]) -> Dict:
        """Check bin collision and validate placement."""
        if not self.dragged_object:
            return {"placed": False, "correct": False}

        obj = self.dragged_object
        obj.dragging = False
        
        # Check collision with bins
        placed_in_bin = None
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
                self.dragged_object = None
                return {"placed": True, "correct": False}
        else:
            # Dropped outside bins - return to spawn
            obj.reset_position()
            self.dragged_object = None
            return {"placed": False, "correct": False}

    def _update(self, dt: float):
        """Update game state."""
        # Process hand tracking
        self._process_hand_tracking()

        # Update bins
        for bin in self.bins:
            bin.update(dt)

        # Update hover states based on hand cursor
        if self.hand_cursor:
            for obj in self.objects:
                if not obj.correctly_placed and not obj.dragging:
                    obj.hover = obj.check_hover(self.hand_cursor)

            # Handle pinch gesture
            if self.is_pinching and not self.dragged_object:
                # Start dragging
                self.start_drag(self.hand_cursor)
            elif not self.is_pinching and self.dragged_object:
                # Release drag
                self.end_drag(self.hand_cursor)
            elif self.is_pinching and self.dragged_object:
                # Continue dragging
                self.update_drag(self.hand_cursor)

        # State-specific updates
        if self.state == self.STATE_READY:
            self.ready_timer -= dt
            if self.ready_timer <= 0:
                self.camera_available = self._init_camera()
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
        for y in range(Theme.HEIGHT):
            t = y / Theme.HEIGHT
            color = tuple(
                int(Theme.BG_TOP[i] * (1 - t) + Theme.BG_BOT[i] * t)
                for i in range(3)
            )
            pygame.draw.line(self.screen, color, (0, y), (Theme.WIDTH, y))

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

    def _draw_hand_cursor(self):
        """Draw hand cursor indicator."""
        if self.hand_cursor:
            # Draw cursor circle
            color = Theme.SUCCESS if self.is_pinching else Theme.HAND_COLOR
            pygame.draw.circle(self.screen, color, self.hand_cursor, 15, 3)
            pygame.draw.circle(self.screen, color, self.hand_cursor, 5)

            # Draw pinch indicator
            if self.is_pinching:
                text = self.fonts["small"].render("PINCH", True, Theme.SUCCESS)
                text_rect = text.get_rect(center=(self.hand_cursor[0], self.hand_cursor[1] - 30))
                self.screen.blit(text, text_rect)

        # No hand warning
        if self.no_hand_detected and self.state == self.STATE_PLAYING:
            warning = self.fonts["body"].render("Show your hand to the camera!", True, Theme.DANGER)
            warning_rect = warning.get_rect(center=(Theme.WIDTH // 2, 700))
            self.screen.blit(warning, warning_rect)

    def _draw_ready_screen(self):
        """Draw start screen with instructions."""
        self._draw_background()

        # Title
        title = self.fonts["huge"].render("Grab & Sort", True, Theme.GOLD)
        title_rect = title.get_rect(center=(Theme.WIDTH // 2, 150))
        self.screen.blit(title, title_rect)

        # Subtitle
        sub = self.fonts["title"].render("Hand Tracking Mode", True, Theme.SECONDARY)
        sub_rect = sub.get_rect(center=(Theme.WIDTH // 2, 220))
        self.screen.blit(sub, sub_rect)

        # Instructions
        instructions = [
            "Use your hand to drag objects!",
            "👆 Point at an object",
            "🤏 Pinch to grab (bring fingers together)",
            "✋ Release to drop",
            "",
            "Sort objects into the correct bins!"
        ]
        
        y = 300
        for line in instructions:
            text_surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 45

        # Starting message
        start_surf = self.fonts["body"].render("Initializing camera...", True, Theme.TEXT_MUTED)
        start_rect = start_surf.get_rect(center=(Theme.WIDTH // 2, 650))
        self.screen.blit(start_surf, start_rect)

    def _draw_game_over(self):
        """Draw game over screen with statistics."""
        self._draw_background()

        # Title
        title = self.fonts["huge"].render("Game Complete!", True, Theme.GOLD)
        title_rect = title.get_rect(center=(Theme.WIDTH // 2, 150))
        self.screen.blit(title, title_rect)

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

    def release_camera(self):
        """Release camera resources."""
        if self.camera:
            self.camera.release()
            self.camera = None
        # Close OpenCV windows
        try:
            cv2.destroyAllWindows()
        except:
            pass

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

            # Handle OpenCV window events
            if self.camera_available:
                key = cv2.waitKey(1)
                if key == 27:  # ESC key in OpenCV window
                    self.running = False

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

                # Draw hand cursor
                self._draw_hand_cursor()

            pygame.display.flip()

        # Calculate final metrics
        accuracy = (self.correct / self.objects_sorted * 100) if self.objects_sorted > 0 else 0
        avg_time = sum(self.round_times) / len(self.round_times) if self.round_times else 0

        # Cleanup
        self.release_camera()
        pygame.quit()

        return {
            "objects_sorted": self.objects_sorted,
            "correct": self.correct,
            "wrong_bins": self.wrong_bins,
            "accuracy": round(accuracy, 1),
            "avg_time": round(avg_time, 2),
            "rounds_completed": self.round_number,
            "mode": "hand_tracking"
        }


def run(child_id: str = "") -> dict:
    """Entry point for Grab & Sort module (Hand Tracking version).
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    game = GrabSortGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print("\n=== Grab & Sort (Hand Tracking) Results ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
