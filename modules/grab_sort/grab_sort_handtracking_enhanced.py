"""
Enhanced Grab & Sort Game with Hand Tracking
Integrates CVZone hand tracking with the existing game logic
"""

import cv2
import numpy as np
import pygame
import time
import random
from typing import List, Tuple, Optional, Dict

# Try to import hand tracking
try:
    from cvzone.HandTrackingModule import HandDetector
    import cvzone
    HAND_TRACKING_AVAILABLE = True
except ImportError:
    HAND_TRACKING_AVAILABLE = False
    print("[GrabSort] Hand tracking not available - install cvzone and mediapipe")

# Import game components
from core.game_api_integration import GameAPIIntegration
from core.recommendations_ui import RecommendationsUI


# ─── THEME ─────────────────────────────────────────────────
class Theme:
    WIDTH = 1280
    HEIGHT = 720
    FPS = 30
    
    # Colors
    BACKGROUND_START = (20, 25, 40)
    BACKGROUND_END = (40, 50, 70)
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (200, 210, 230)
    TEXT_MUTED = (150, 160, 180)
    GOLD = (255, 215, 0)
    SUCCESS = (76, 175, 80)
    DANGER = (244, 67, 54)
    
    # Hand tracking colors
    HAND_COLOR = (255, 0, 255)  # Magenta
    CURSOR_COLOR = (0, 255, 255)  # Cyan
    GRAB_COLOR = (0, 255, 0)  # Green when grabbing
    
    FONT_FAMILIES = ["Arial", "Helvetica", "Segoe UI", "sans-serif"]


# ─── CATEGORY DATA ────────────────────────────────────────
CATEGORY_ORDER = ["colors", "animals", "shapes", "food_groups"]


# ─── DRAGGABLE OBJECT CLASS ───────────────────────────────
class DraggableObject:
    """Represents a draggable object with hand tracking support."""
    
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
    
    def is_cursor_over(self, cursor_pos: Tuple[int, int]) -> bool:
        """Check if cursor is over this object."""
        return self.rect.collidepoint(cursor_pos)
    
    def draw(self, surface: pygame.Surface, fonts: dict):
        """Draw the object."""
        # Draw object body
        pygame.draw.rect(surface, self.color, self.rect, border_radius=12)
        
        # Draw border (thicker if hovering or dragging)
        border_width = 4 if self.hover or self.dragging else 2
        border_color = Theme.GRAB_COLOR if self.dragging else (50, 50, 50)
        pygame.draw.rect(surface, border_color, self.rect, border_width, border_radius=12)
        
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
    
    def accepts(self, obj: DraggableObject) -> bool:
        """Check if object belongs in this bin."""
        return obj.category == self.category
    
    def animate_feedback(self, correct: bool) -> None:
        """Show visual feedback."""
        self.flash_timer = 0.5
        self.flash_color = Theme.SUCCESS if correct else Theme.DANGER
    
    def update(self, dt: float):
        """Update animations."""
        if self.flash_timer > 0:
            self.flash_timer = max(0, self.flash_timer - dt)
    
    def draw(self, surface: pygame.Surface, fonts: dict):
        """Draw the bin."""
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
        pygame.draw.rect(surface, color, self.rect, border_radius=16)
        pygame.draw.rect(surface, (50, 50, 50), self.rect, 3, border_radius=16)
        
        # Draw category label
        text_surf = fonts["subtitle"].render(self.category, True, Theme.TEXT_PRIMARY)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


# ─── MAIN GAME ─────────────────────────────────────────────
class GrabSortHandTracking(GameAPIIntegration):
    """Grab & Sort game with hand tracking support."""
    
    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_FEEDBACK = "feedback"
    STATE_GAME_OVER = "game_over"
    
    def __init__(self, child_id: str, camera_index: int = 0):
        # Initialize parent GameAPIIntegration
        super().__init__(
            child_id=child_id,
            module_name="grab_sort",
            category="colors"
        )
        
        self.camera_index = camera_index
        self.state = self.STATE_READY
        self.running = True
        
        # Game data
        self.round_number = 0
        self.objects: List[DraggableObject] = []
        self.bins: List[CategoryBin] = []
        self.dragged_object: Optional[DraggableObject] = None
        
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
        
        # Hand tracking
        self.hand_tracking_enabled = HAND_TRACKING_AVAILABLE
        self.camera = None
        self.detector = None
        self.hand_cursor = None
        self.is_grabbing = False
        self.grab_threshold = 30  # Distance between index and middle finger
        
    def _init_pygame(self):
        """Initialize Pygame and hand tracking."""
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("🎯 Grab & Sort - Hand Tracking")
        self.clock = pygame.time.Clock()
        
        # Load fonts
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
        
        # Initialize hand tracking
        if self.hand_tracking_enabled:
            try:
                self.camera = cv2.VideoCapture(self.camera_index)
                self.camera.set(3, Theme.WIDTH)
                self.camera.set(4, Theme.HEIGHT)
                
                # Warmup
                for _ in range(5):
                    self.camera.read()
                
                self.detector = HandDetector(detectionCon=0.8, maxHands=1)
                print("[GrabSort] ✓ Hand tracking enabled")
            except Exception as e:
                print(f"[GrabSort] Hand tracking init failed: {e}")
                self.hand_tracking_enabled = False
        
        # Initialize RecommendationsUI
        self.recommendations_ui = RecommendationsUI(self.screen, self.fonts)
    
    def _load_category_data(self, category_name: str) -> Dict:
        """Load category data from API with offline fallback."""
        self.category = category_name
        questions = self.load_questions_from_api(difficulty="medium", count=6)
        
        if questions and len(questions) > 0:
            return self._transform_questions_to_category_data(questions, category_name)
        
        return {
            "bins": ["Category A", "Category B"],
            "objects": []
        }
    
    def _transform_questions_to_category_data(self, questions: List[Dict], category_name: str) -> Dict:
        """Transform API questions to game format."""
        bins_set = set()
        objects_list = []
        
        for question in questions:
            if "options" in question and "correct_option" in question:
                correct_idx = question["correct_option"]
                if 0 <= correct_idx < len(question["options"]):
                    correct_option = question["options"][correct_idx]
                    bin_name = correct_option.get("text", "")
                    
                    if bin_name:
                        bins_set.add(bin_name)
                        
                        # Extract color
                        color = correct_option.get("color", [100, 100, 100])
                        if isinstance(color, list) and len(color) == 3:
                            color_tuple = tuple(color)
                        else:
                            color_tuple = (100, 100, 100)
                        
                        # Add object
                        object_name = question.get("question", f"Item {len(objects_list)}")
                        objects_list.append((object_name, bin_name, color_tuple))
        
        return {
            "bins": list(bins_set),
            "objects": objects_list
        }
    
    def setup_round(self) -> None:
        """Create a new sorting round."""
        self.round_number += 1
        category_name = CATEGORY_ORDER[(self.round_number - 1) % len(CATEGORY_ORDER)]
        category_data = self._load_category_data(category_name)
        
        # Create bins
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
        
        # Create objects
        available_objects = category_data["objects"].copy()
        random.shuffle(available_objects)
        selected_objects = available_objects[:3]
        
        self.objects = []
        obj_spacing = Theme.WIDTH // 4
        for i, (name, cat, color) in enumerate(selected_objects):
            x = obj_spacing + i * obj_spacing
            y = 120
            obj = DraggableObject(name, cat, color, (x, y))
            self.objects.append(obj)
        
        self.round_start_time = time.time()
    
    def _process_hand_tracking(self):
        """Process hand tracking and update cursor position."""
        if not self.hand_tracking_enabled or not self.camera:
            return
        
        success, img = self.camera.read()
        if not success:
            return
        
        img = cv2.flip(img, 1)
        img = self.detector.findHands(img)
        lmList, _ = self.detector.findPosition(img)
        
        if lmList:
            # Get index finger tip position (landmark 8)
            index_finger = lmList[8]
            self.hand_cursor = (index_finger[0], index_finger[1])
            
            # Check if grabbing (distance between index and middle finger)
            distance, _, _ = self.detector.findDistance(8, 12, img, draw=False)
            self.is_grabbing = distance < self.grab_threshold
            
            # Draw hand tracking visualization
            cv2.circle(img, self.hand_cursor, 15, Theme.CURSOR_COLOR if not self.is_grabbing else Theme.GRAB_COLOR, cv2.FILLED)
            cv2.putText(img, f"Grab: {self.is_grabbing}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        else:
            self.hand_cursor = None
            self.is_grabbing = False
        
        cv2.imshow("Hand Tracking", img)
        cv2.waitKey(1)
    
    def _handle_hand_interaction(self):
        """Handle object dragging with hand tracking."""
        if not self.hand_cursor or self.state != self.STATE_PLAYING:
            return
        
        # Start grab
        if self.is_grabbing and not self.dragged_object:
            for obj in self.objects:
                if not obj.correctly_placed and obj.is_cursor_over(self.hand_cursor):
                    obj.dragging = True
                    self.dragged_object = obj
                    break
        
        # Update drag position
        if self.dragged_object and self.is_grabbing:
            self.dragged_object.update_position(self.hand_cursor)
        
        # End grab
        if not self.is_grabbing and self.dragged_object:
            self._check_drop(self.hand_cursor)
            self.dragged_object.dragging = False
            self.dragged_object = None
    
    def _check_drop(self, pos: Tuple[int, int]) -> None:
        """Check if dragged object was dropped in correct bin."""
        if not self.dragged_object:
            return
        
        for bin in self.bins:
            if self.dragged_object.check_collision(bin.rect):
                correct = bin.accepts(self.dragged_object)
                bin.animate_feedback(correct)
                
                if correct:
                    self.dragged_object.correctly_placed = True
                    self.correct += 1
                else:
                    self.dragged_object.reset_position()
                    self.wrong_bins += 1
                
                self.objects_sorted += 1
                
                # Check if round complete
                if all(obj.correctly_placed for obj in self.objects):
                    round_time = time.time() - self.round_start_time
                    self.round_times.append(round_time)
                    self.state = self.STATE_FEEDBACK
                    self.feedback_timer = 1.5
                
                return
        
        # Dropped outside bins
        self.dragged_object.reset_position()
    
    def _update(self, dt: float):
        """Update game state."""
        # Update bins
        for bin in self.bins:
            bin.update(dt)
        
        # Update hover states
        cursor_pos = self.hand_cursor if self.hand_cursor else pygame.mouse.get_pos()
        for obj in self.objects:
            if not obj.correctly_placed and not obj.dragging:
                obj.hover = obj.is_cursor_over(cursor_pos)
        
        # State updates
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
        for y in range(Theme.HEIGHT):
            t = y / Theme.HEIGHT
            color = tuple(
                int(Theme.BACKGROUND_START[i] * (1 - t) + Theme.BACKGROUND_END[i] * t)
                for i in range(3)
            )
            pygame.draw.line(self.screen, color, (0, y), (Theme.WIDTH, y))
    
    def _draw_hud(self):
        """Draw HUD."""
        # Round number
        round_text = f"Round {self.round_number}/10"
        round_surf = self.fonts["hud"].render(round_text, True, Theme.TEXT_PRIMARY)
        round_rect = round_surf.get_rect(left=20, centery=30)
        self.screen.blit(round_surf, round_rect)
        
        # Score
        score_text = f"Correct: {self.correct}"
        score_surf = self.fonts["hud"].render(score_text, True, Theme.SUCCESS)
        score_rect = score_surf.get_rect(centerx=Theme.WIDTH // 2, centery=30)
        self.screen.blit(score_surf, score_rect)
        
        # Wrong
        wrong_text = f"Wrong: {self.wrong_bins}"
        wrong_surf = self.fonts["hud"].render(wrong_text, True, Theme.DANGER)
        wrong_rect = wrong_surf.get_rect(right=Theme.WIDTH - 20, centery=30)
        self.screen.blit(wrong_surf, wrong_rect)
        
        # Hand tracking status
        if self.hand_tracking_enabled:
            status_text = "✋ Hand Tracking Active" if self.hand_cursor else "✋ Show Hand"
            status_color = Theme.SUCCESS if self.hand_cursor else Theme.TEXT_MUTED
            status_surf = self.fonts["small"].render(status_text, True, status_color)
            status_rect = status_surf.get_rect(left=20, top=60)
            self.screen.blit(status_surf, status_rect)
    
    def _draw_ready_screen(self):
        """Draw start screen."""
        self._draw_background()
        
        title_surf = self.fonts["huge"].render("Grab & Sort", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)
        
        instructions = [
            "Use your hand to grab and sort objects!",
            "Pinch fingers together to grab",
            "Release to drop into bins",
            "Complete 10 rounds to finish"
        ]
        
        y = 320
        for line in instructions:
            text_surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 50
    
    def _draw_game_over(self):
        """Draw game over screen."""
        self._draw_background()
        
        title_surf = self.fonts["huge"].render("Game Over!", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 150))
        self.screen.blit(title_surf, title_rect)
        
        accuracy = (self.correct / self.objects_sorted * 100) if self.objects_sorted > 0 else 0
        stats = [
            f"Correct: {self.correct}",
            f"Wrong: {self.wrong_bins}",
            f"Accuracy: {accuracy:.1f}%"
        ]
        
        y = 300
        for stat in stats:
            text_surf = self.fonts["subtitle"].render(stat, True, Theme.TEXT_PRIMARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 50
    
    def _show_recommendations_screen(self, recommendations: dict) -> None:
        """Display AI recommendations."""
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting = False
                    self.running = False
                elif event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    waiting = False
            
            self._draw_background()
            self._draw_game_over()
            
            panel_x = Theme.WIDTH // 2 - 300
            panel_y = 450
            self.recommendations_ui.render(recommendations, position=(panel_x, panel_y))
            
            instruction_text = self.fonts["small"].render(
                "Press any key to continue...", 
                True, 
                Theme.TEXT_SECONDARY
            )
            instruction_rect = instruction_text.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT - 30))
            self.screen.blit(instruction_text, instruction_rect)
            
            pygame.display.flip()
            self.clock.tick(Theme.FPS)
    
    def run(self) -> dict:
        """Execute game loop."""
        self._init_pygame()
        
        while self.running:
            dt = self.clock.tick(Theme.FPS) / 1000.0
            
            # Process hand tracking
            self._process_hand_tracking()
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
            
            # Handle hand interaction
            self._handle_hand_interaction()
            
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
                
                for bin in self.bins:
                    bin.draw(self.screen, self.fonts)
                
                for obj in self.objects:
                    if not obj.correctly_placed:
                        obj.draw(self.screen, self.fonts)
            
            pygame.display.flip()
        
        # Cleanup
        if self.camera:
            self.camera.release()
            cv2.destroyAllWindows()
        
        # Calculate metrics
        accuracy = (self.correct / self.objects_sorted * 100) if self.objects_sorted > 0 else 0
        avg_time = sum(self.round_times) / len(self.round_times) if self.round_times else 0
        total_duration = time.time() - self.start_time if self.start_time > 0 else 0
        
        # Get recommendations
        if self.is_api_available():
            recommendations = self.get_recommendations()
            if recommendations:
                self._show_recommendations_screen(recommendations)
        
        pygame.quit()
        
        # Save session
        metrics = {
            "score": self.correct,
            "accuracy": round(accuracy / 100, 2),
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
        
        def on_save_complete(result):
            if result:
                print("✓ Session saved to cloud")
            else:
                print("✓ Session saved locally (offline mode)")
        
        self.save_session_async(metrics, callback=on_save_complete)
        
        return {
            "objects_sorted": self.objects_sorted,
            "correct": self.correct,
            "wrong_bins": self.wrong_bins,
            "accuracy": round(accuracy, 1),
            "avg_time": round(avg_time, 2),
            "rounds_completed": self.round_number
        }


def run(child_id: str = "test_child", camera_index: int = 0) -> dict:
    """Entry point for hand tracking grab & sort."""
    game = GrabSortHandTracking(child_id, camera_index)
    return game.run()


if __name__ == "__main__":
    print("Starting Grab & Sort with Hand Tracking...")
    print("Make sure your camera is connected!")
    print("Pinch your index and middle fingers together to grab objects")
    print()
    
    result = run(camera_index=0)  # Try camera_index=1 or 2 if 0 doesn't work
    print(f"\nGame Over! Results: {result}")
