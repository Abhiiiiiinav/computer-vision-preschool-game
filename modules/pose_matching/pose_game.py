"""
Pose Matching Game Module — Camera-Based Pose Mirroring Game
=============================================================
Educational game where children match target poses using real-time body tracking,
developing gross motor skills and body awareness.

Usage:
    from modules.pose_matching.pose_game import run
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
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("[PoseGame] WARNING: opencv-python not installed. Camera mode will not work.")

from modules.pose_matching.pose_comparator import PoseComparator, MP_AVAILABLE


# ─── THEME ────────────────────────────────────────────────
class Theme:
    WIDTH = 1024
    HEIGHT = 768
    FPS = 30  # Lower FPS for camera mode

    # Backgrounds
    BG_TOP = (30, 40, 60)
    BG_BOT = (50, 70, 100)

    # UI Colors
    TEXT_PRIMARY = (255, 255, 255)
    TEXT_SECONDARY = (180, 200, 230)
    TEXT_MUTED = (120, 140, 170)
    GOLD = (255, 210, 70)
    SUCCESS = (100, 220, 150)
    DANGER = (255, 100, 120)
    HUD_BG = (40, 50, 75)

    # Meter Colors
    METER_LOW = (255, 100, 120)
    METER_MED = (255, 210, 70)
    METER_HIGH = (100, 220, 150)

    # Fonts
    FONT_FAMILIES = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]


# ─── TARGET POSE DATA ─────────────────────────────────────
# Embedded target poses (normalized keypoints)
TARGET_POSES = [
    {
        "name": "Arms Up",
        "description": "Raise both arms straight up!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -0.6, "y": -0.8}, {"x": 0.6, "y": -0.8},  # elbows (up)
            {"x": -0.7, "y": -1.5}, {"x": 0.7, "y": -1.5},  # wrists (up)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    },
    {
        "name": "T-Pose",
        "description": "Make a T shape with your arms!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -1.0, "y": 0.0}, {"x": 1.0, "y": 0.0},  # elbows (out)
            {"x": -1.5, "y": 0.0}, {"x": 1.5, "y": 0.0},  # wrists (out)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    },
    {
        "name": "Hands on Hips",
        "description": "Put your hands on your hips!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -0.4, "y": 0.5}, {"x": 0.4, "y": 0.5},  # elbows (bent)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # wrists (on hips)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    },
    {
        "name": "Star Jump",
        "description": "Jump like a star with arms and legs wide!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -1.0, "y": -0.3}, {"x": 1.0, "y": -0.3},  # elbows (diagonal up)
            {"x": -1.3, "y": -0.8}, {"x": 1.3, "y": -0.8},  # wrists (diagonal up)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.8, "y": 1.8}, {"x": 0.8, "y": 1.8},  # knees (wide)
            {"x": -1.2, "y": 2.5}, {"x": 1.2, "y": 2.5},  # ankles (wide)
        ]
    },
    {
        "name": "Standing Tall",
        "description": "Stand up straight with arms at sides!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -0.5, "y": 0.5}, {"x": 0.5, "y": 0.5},  # elbows (down)
            {"x": -0.5, "y": 1.0}, {"x": 0.5, "y": 1.0},  # wrists (down)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    },
    {
        "name": "Arms Forward",
        "description": "Reach both arms straight forward!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -0.5, "y": -0.3}, {"x": 0.5, "y": -0.3},  # elbows (forward)
            {"x": -0.5, "y": -0.6}, {"x": 0.5, "y": -0.6},  # wrists (forward)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    },
    {
        "name": "One Arm Up",
        "description": "Raise your right arm up high!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -0.5, "y": 0.5}, {"x": 0.6, "y": -0.8},  # elbows (left down, right up)
            {"x": -0.5, "y": 1.0}, {"x": 0.7, "y": -1.5},  # wrists (left down, right up)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    },
    {
        "name": "Warrior Pose",
        "description": "Stand strong with arms out to the sides!",
        "keypoints": [
            {"x": -0.5, "y": 0.0}, {"x": 0.5, "y": 0.0},  # shoulders
            {"x": -1.2, "y": 0.1}, {"x": 1.2, "y": 0.1},  # elbows (wide)
            {"x": -1.8, "y": 0.2}, {"x": 1.8, "y": 0.2},  # wrists (wide)
            {"x": -0.3, "y": 1.0}, {"x": 0.3, "y": 1.0},  # hips
            {"x": -0.3, "y": 2.0}, {"x": 0.3, "y": 2.0},  # knees
            {"x": -0.3, "y": 3.0}, {"x": 0.3, "y": 3.0},  # ankles
        ]
    }
]


# ─── POSE ROUND CLASS ─────────────────────────────────────
class PoseRound:
    """Represents a single pose matching challenge."""

    def __init__(self, pose_data: dict):
        self.pose_name = pose_data["name"]
        self.description = pose_data["description"]
        self.target_keypoints = [(kp["x"], kp["y"]) for kp in pose_data["keypoints"]]
        self.max_similarity = 0.0
        self.success = False

    def update_similarity(self, similarity: float) -> float:
        """Update max similarity and return current similarity."""
        self.max_similarity = max(self.max_similarity, similarity)
        return similarity

    def is_success(self, similarity: float) -> bool:
        """Check if similarity meets threshold (≥82%)."""
        return similarity >= 0.82


# ─── SIMILARITY METER CLASS ───────────────────────────────
class SimilarityMeter:
    """Visual meter showing real-time pose similarity."""

    def __init__(self, rect: pygame.Rect):
        self.rect = rect
        self.similarity = 0.0

    def update(self, similarity: float) -> None:
        """Update meter fill level (0.0 to 1.0)."""
        self.similarity = max(0.0, min(1.0, similarity))

    def draw(self, surface: pygame.Surface, fonts: dict):
        """Render meter with color gradient (red → yellow → green)."""
        # Background
        pygame.draw.rect(surface, (40, 40, 40), self.rect, border_radius=10)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 2, border_radius=10)

        # Fill
        if self.similarity > 0:
            fill_width = int(self.rect.width * self.similarity)
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)

            # Color gradient based on similarity
            if self.similarity < 0.5:
                color = Theme.METER_LOW
            elif self.similarity < 0.8:
                color = Theme.METER_MED
            else:
                color = Theme.METER_HIGH

            pygame.draw.rect(surface, color, fill_rect, border_radius=10)

        # Percentage text
        percent_text = f"{int(self.similarity * 100)}%"
        text_surf = fonts["body"].render(percent_text, True, Theme.TEXT_PRIMARY)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


# ─── MAIN GAME ─────────────────────────────────────────────
class PoseGame:
    """Main game controller for pose matching."""

    STATE_READY = "ready"
    STATE_PLAYING = "playing"
    STATE_SUCCESS = "success"
    STATE_TIMEOUT = "timeout"
    STATE_GAME_OVER = "game_over"

    def __init__(self, child_id: str):
        self.child_id = child_id
        self.state = self.STATE_READY
        self.running = True

        # Camera and pose detection
        self.camera = None
        self.cam_manager = None
        self.pose_comparator = None
        self.camera_available = False

        # Game data
        self.poses = TARGET_POSES.copy()
        random.shuffle(self.poses)
        self.current_pose_index = 0
        self.current_round: Optional[PoseRound] = None

        # Stats
        self.poses_attempted = 0
        self.poses_matched = 0
        self.similarity_scores: List[float] = []
        self.best_similarity = 0.0
        self.start_time = 0.0

        # UI
        self.ready_timer = 2.0
        self.success_timer = 0.0
        self.timeout_timer = 30.0
        self.similarity_meter = SimilarityMeter(pygame.Rect(550, 650, 400, 50))
        self.current_similarity = 0.0
        self.no_pose_detected = False

    def _init_pygame(self):
        """Initialize Pygame window and resources."""
        pygame.init()
        self.screen = pygame.display.set_mode((Theme.WIDTH, Theme.HEIGHT))
        pygame.display.set_caption("🤸 Pose Matching")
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
        """Initialize camera via CameraManager and PoseComparator."""
        if not CV2_AVAILABLE or not MP_AVAILABLE:
            print("[PoseGame] Camera or MediaPipe not available")
            return False

        try:
            from core.camera_manager import CameraManager
            self.cam_manager = CameraManager.get_instance(
                camera_id=0, width=640, height=480
            )
            if not self.cam_manager.is_opened():
                self.cam_manager = None
                print("[PoseGame] CameraManager failed to open camera")
                return False

            self.camera = True  # flag for compatibility checks
            self.pose_comparator = PoseComparator(match_threshold=0.82)
            print("[PoseGame] Camera initialized via CameraManager")
            return True
        except Exception as e:
            print(f"[PoseGame] Camera initialization error: {e}")
            return False

    def setup_pose(self):
        """Load the next pose challenge."""
        if self.current_pose_index >= len(self.poses):
            self.state = self.STATE_GAME_OVER
            return

        pose_data = self.poses[self.current_pose_index]
        self.current_round = PoseRound(pose_data)
        self.poses_attempted += 1
        self.timeout_timer = 30.0
        self.current_similarity = 0.0

    def _update(self, dt: float):
        """Update game state."""
        if self.state == self.STATE_READY:
            self.ready_timer -= dt
            if self.ready_timer <= 0:
                self.camera_available = self._init_camera()
                if self.camera_available:
                    self.state = self.STATE_PLAYING
                    self.setup_pose()
                    self.start_time = time.time()
                else:
                    # Fallback to quiz mode - will be handled in run()
                    self.state = self.STATE_GAME_OVER
                    print("[PoseGame] Camera unavailable, will use quiz mode")

        elif self.state == self.STATE_PLAYING:
            # Capture and process frame
            if self.camera_available and self.cam_manager:
                frame = self.cam_manager.get_frame()
                if frame is not None:
                    # Extract landmarks
                    landmarks = self.pose_comparator.extract_landmarks(frame)
                    
                    if landmarks:
                        self.no_pose_detected = False
                        # Normalize and compare
                        normalized = self.pose_comparator.normalize_landmarks(landmarks)
                        
                        # Calculate similarity
                        self.current_similarity = self._calculate_similarity(
                            normalized, self.current_round.target_keypoints
                        )
                        
                        self.current_round.update_similarity(self.current_similarity)
                        self.similarity_meter.update(self.current_similarity)
                        
                        # Check for success
                        if self.current_round.is_success(self.current_similarity):
                            self.poses_matched += 1
                            self.similarity_scores.append(self.current_round.max_similarity)
                            self.best_similarity = max(self.best_similarity, self.current_round.max_similarity)
                            self.state = self.STATE_SUCCESS
                            self.success_timer = 2.0
                        else:
                            # Update timeout only when pose detected
                            self.timeout_timer -= dt
                    else:
                        self.no_pose_detected = True
                        # Don't count timeout when no pose detected
                
                # Check timeout
                if self.timeout_timer <= 0:
                    self.similarity_scores.append(self.current_round.max_similarity)
                    self.best_similarity = max(self.best_similarity, self.current_round.max_similarity)
                    self.state = self.STATE_TIMEOUT
                    self.success_timer = 2.0

        elif self.state == self.STATE_SUCCESS or self.state == self.STATE_TIMEOUT:
            self.success_timer -= dt
            if self.success_timer <= 0:
                self.current_pose_index += 1
                if self.current_pose_index >= len(self.poses):
                    self.state = self.STATE_GAME_OVER
                else:
                    self.setup_pose()
                    self.state = self.STATE_PLAYING

    def _calculate_similarity(
        self, live_keypoints: List[Tuple[float, float]], target_keypoints: List[Tuple[float, float]]
    ) -> float:
        """Calculate cosine similarity between live and target poses."""
        if len(live_keypoints) != len(target_keypoints):
            return 0.0

        # Flatten to vectors
        live_vec = [coord for pt in live_keypoints for coord in pt]
        target_vec = [coord for pt in target_keypoints for coord in pt]

        # Compute cosine similarity
        dot_product = sum(a * b for a, b in zip(live_vec, target_vec))
        live_mag = math.sqrt(sum(x * x for x in live_vec))
        target_mag = math.sqrt(sum(x * x for x in target_vec))

        if live_mag < 1e-8 or target_mag < 1e-8:
            return 0.0

        similarity = dot_product / (live_mag * target_mag)
        return max(0.0, min(1.0, similarity))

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
        progress_text = f"Pose {self.poses_attempted}/{len(self.poses)}"
        progress_surf = self.fonts["hud"].render(progress_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(progress_surf, (20, 18))

        # Matched
        matched_text = f"Matched: {self.poses_matched}"
        matched_surf = self.fonts["hud"].render(matched_text, True, Theme.SUCCESS)
        matched_rect = matched_surf.get_rect(center=(Theme.WIDTH // 2, 30))
        self.screen.blit(matched_surf, matched_rect)

        # Timer
        timer_text = f"Time: {int(self.timeout_timer)}s"
        timer_surf = self.fonts["hud"].render(timer_text, True, Theme.TEXT_SECONDARY)
        timer_rect = timer_surf.get_rect(right=Theme.WIDTH - 20, centery=30)
        self.screen.blit(timer_surf, timer_rect)

    def _draw_target_pose(self):
        """Draw target pose description and stick figure."""
        # Left side - target pose
        left_rect = pygame.Rect(50, 100, 450, 500)
        pygame.draw.rect(self.screen, (40, 50, 75), left_rect, border_radius=15)
        pygame.draw.rect(self.screen, (80, 100, 140), left_rect, 3, border_radius=15)

        # Pose name
        name_surf = self.fonts["title"].render(self.current_round.pose_name, True, Theme.GOLD)
        name_rect = name_surf.get_rect(center=(left_rect.centerx, left_rect.y + 50))
        self.screen.blit(name_surf, name_rect)

        # Description
        desc_surf = self.fonts["subtitle"].render(self.current_round.description, True, Theme.TEXT_SECONDARY)
        desc_rect = desc_surf.get_rect(center=(left_rect.centerx, left_rect.y + 110))
        self.screen.blit(desc_surf, desc_rect)

        # Stick figure (simplified)
        stick_center_x = left_rect.centerx
        stick_center_y = left_rect.centery + 50
        self._draw_stick_figure(stick_center_x, stick_center_y, 80)

    def _draw_stick_figure(self, cx: int, cy: int, scale: int):
        """Draw a simple stick figure."""
        # Head
        pygame.draw.circle(self.screen, Theme.TEXT_PRIMARY, (cx, cy - scale), scale // 4, 2)
        
        # Body
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy - scale * 0.75), (cx, cy + scale * 0.5), 3)
        
        # Arms (T-pose style for simplicity)
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx - scale * 0.6, cy - scale * 0.3), 
                        (cx + scale * 0.6, cy - scale * 0.3), 3)
        
        # Legs
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy + scale * 0.5), 
                        (cx - scale * 0.3, cy + scale), 3)
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy + scale * 0.5), 
                        (cx + scale * 0.3, cy + scale), 3)

    def _draw_camera_feed(self):
        """Draw live camera feed."""
        if not self.camera_available:
            return

        if not self.cam_manager:
            return
        frame = self.cam_manager.get_frame()
        if frame is None:
            return

        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)

        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Resize to fit right side
        target_width = 450
        target_height = 400
        frame_resized = cv2.resize(frame_rgb, (target_width, target_height))

        # Convert to pygame surface
        frame_surface = pygame.surfarray.make_surface(frame_resized.swapaxes(0, 1))

        # Draw on right side
        right_rect = pygame.Rect(524, 100, target_width, target_height)
        self.screen.blit(frame_surface, right_rect)

        # Border
        pygame.draw.rect(self.screen, (80, 100, 140), right_rect, 3, border_radius=15)

        # No pose detected warning
        if self.no_pose_detected:
            warning_surf = self.fonts["subtitle"].render("Can't see you!", True, Theme.DANGER)
            warning_rect = warning_surf.get_rect(center=(right_rect.centerx, right_rect.centery))
            
            # Background for text
            bg_rect = warning_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, (0, 0, 0, 180), bg_rect, border_radius=8)
            self.screen.blit(warning_surf, warning_rect)

    def _draw_ready_screen(self):
        """Draw start screen with instructions."""
        self._draw_background()

        # Title
        title_surf = self.fonts["huge"].render("Pose Matching", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)

        # Instructions
        instructions = [
            "Match the target poses with your body!",
            "Get 82% similarity to succeed.",
            "Complete all 8 poses!"
        ]
        
        y = 320
        for line in instructions:
            text_surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 50

        # Starting message
        start_surf = self.fonts["body"].render("Initializing camera...", True, Theme.TEXT_MUTED)
        start_rect = start_surf.get_rect(center=(Theme.WIDTH // 2, 550))
        self.screen.blit(start_surf, start_rect)

    def _draw_game_over(self):
        """Draw game over screen with statistics."""
        self._draw_background()

        # Title
        title_surf = self.fonts["huge"].render("Game Complete!", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 120))
        self.screen.blit(title_surf, title_rect)

        # Calculate metrics
        avg_similarity = (sum(self.similarity_scores) / len(self.similarity_scores) * 100) if self.similarity_scores else 0
        accuracy = (self.poses_matched / self.poses_attempted * 100) if self.poses_attempted > 0 else 0

        # Stats
        stats = [
            f"Poses Matched: {self.poses_matched}/{self.poses_attempted}",
            f"Average Similarity: {avg_similarity:.1f}%",
            f"Best Similarity: {self.best_similarity * 100:.1f}%",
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

    def release_camera(self):
        """Release camera resources via CameraManager."""
        if self.cam_manager:
            try:
                from core.camera_manager import CameraManager
                CameraManager.reset_instance()
            except Exception:
                pass
            self.cam_manager = None
            self.camera = None
        if self.pose_comparator:
            self.pose_comparator.release()
            self.pose_comparator = None

    def _fallback_quiz_mode(self) -> dict:
        """Run pose quiz mode if camera unavailable."""
        print("[PoseGame] Running in quiz mode (no camera)")
        
        # Reset state for quiz mode
        self.state = "quiz_ready"
        quiz_round = 0
        quiz_correct = 0
        quiz_total = min(8, len(self.poses))
        
        while self.running and quiz_round < quiz_total:
            dt = self.clock.tick(Theme.FPS) / 1000.0
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if self.state == "quiz_playing":
                        # Check which pose image was clicked
                        mouse_pos = event.pos
                        for i, rect in enumerate(self.quiz_option_rects):
                            if rect.collidepoint(mouse_pos):
                                # Check if correct
                                if i == self.quiz_correct_index:
                                    quiz_correct += 1
                                    self.state = "quiz_feedback"
                                    self.feedback_correct = True
                                    self.feedback_message = "Correct!"
                                else:
                                    self.state = "quiz_feedback"
                                    self.feedback_correct = False
                                    self.feedback_message = "Not quite!"
                                self.feedback_timer = 2.0
                                break
            
            # Update state
            if self.state == "quiz_ready":
                self.ready_timer -= dt
                if self.ready_timer <= 0:
                    self.state = "quiz_playing"
                    quiz_round += 1
                    self._setup_quiz_round(quiz_round - 1)
            elif self.state == "quiz_feedback":
                self.feedback_timer -= dt
                if self.feedback_timer <= 0:
                    if quiz_round >= quiz_total:
                        self.state = "quiz_game_over"
                    else:
                        self.state = "quiz_playing"
                        quiz_round += 1
                        self._setup_quiz_round(quiz_round - 1)
            
            # Draw
            if self.state == "quiz_ready":
                self._draw_quiz_ready_screen()
            elif self.state == "quiz_playing":
                self._draw_quiz_round()
            elif self.state == "quiz_feedback":
                self._draw_quiz_feedback()
            elif self.state == "quiz_game_over":
                self._draw_quiz_game_over(quiz_correct, quiz_total)
                # Wait a bit then exit
                self.feedback_timer -= dt
                if self.feedback_timer < -2.0:
                    self.running = False
            
            pygame.display.flip()
        
        # Calculate quiz metrics
        accuracy = (quiz_correct / quiz_total * 100) if quiz_total > 0 else 0
        
        return {
            "poses_attempted": quiz_total,
            "poses_matched": quiz_correct,
            "avg_similarity": 0.0,  # N/A for quiz mode
            "best_similarity": 0.0,  # N/A for quiz mode
            "accuracy": round(accuracy, 1),
            "mode": "quiz"
        }
    
    def _setup_quiz_round(self, pose_index: int):
        """Setup a quiz round with 4 pose options."""
        # Select the target pose
        self.current_quiz_pose = self.poses[pose_index]
        
        # Create 4 options (1 correct + 3 random others)
        options = [self.current_quiz_pose]
        other_poses = [p for p in self.poses if p != self.current_quiz_pose]
        random.shuffle(other_poses)
        options.extend(other_poses[:3])
        
        # Shuffle options
        random.shuffle(options)
        self.quiz_correct_index = options.index(self.current_quiz_pose)
        self.quiz_options = options
        
        # Create rectangles for clickable areas
        card_width = 200
        card_height = 250
        spacing = 30
        start_x = (Theme.WIDTH - (card_width * 4 + spacing * 3)) // 2
        y = 400
        
        self.quiz_option_rects = []
        for i in range(4):
            x = start_x + i * (card_width + spacing)
            rect = pygame.Rect(x, y, card_width, card_height)
            self.quiz_option_rects.append(rect)
    
    def _draw_quiz_ready_screen(self):
        """Draw quiz mode start screen."""
        self._draw_background()
        
        title_surf = self.fonts["huge"].render("Pose Quiz Mode", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 200))
        self.screen.blit(title_surf, title_rect)
        
        instructions = [
            "Camera not available!",
            "Click the image that matches the pose description.",
            "Get ready..."
        ]
        
        y = 320
        for line in instructions:
            text_surf = self.fonts["subtitle"].render(line, True, Theme.TEXT_SECONDARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 50
    
    def _draw_quiz_round(self):
        """Draw quiz round with pose description and 4 options."""
        self._draw_background()
        
        # HUD
        hud_rect = pygame.Rect(0, 0, Theme.WIDTH, 60)
        pygame.draw.rect(self.screen, Theme.HUD_BG, hud_rect)
        
        progress_text = f"Pose {self.poses_attempted + 1}/{len(self.poses)}"
        progress_surf = self.fonts["hud"].render(progress_text, True, Theme.TEXT_PRIMARY)
        self.screen.blit(progress_surf, (20, 18))
        
        # Pose description
        desc_surf = self.fonts["title"].render(self.current_quiz_pose["name"], True, Theme.GOLD)
        desc_rect = desc_surf.get_rect(center=(Theme.WIDTH // 2, 120))
        self.screen.blit(desc_surf, desc_rect)
        
        instruction_surf = self.fonts["subtitle"].render(self.current_quiz_pose["description"], True, Theme.TEXT_SECONDARY)
        instruction_rect = instruction_surf.get_rect(center=(Theme.WIDTH // 2, 180))
        self.screen.blit(instruction_surf, instruction_rect)
        
        # Instruction
        click_surf = self.fonts["body"].render("Click the matching pose:", True, Theme.TEXT_MUTED)
        click_rect = click_surf.get_rect(center=(Theme.WIDTH // 2, 250))
        self.screen.blit(click_surf, click_rect)
        
        # Draw 4 pose option cards
        mouse_pos = pygame.mouse.get_pos()
        for i, (pose, rect) in enumerate(zip(self.quiz_options, self.quiz_option_rects)):
            hover = rect.collidepoint(mouse_pos)
            
            # Card background
            bg_color = Theme.CARD_HOVER if hover else Theme.CARD_BG
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
            border_width = 4 if hover else 2
            pygame.draw.rect(self.screen, Theme.CARD_BORDER, rect, border_width, border_radius=12)
            
            # Draw simplified stick figure for this pose
            stick_cx = rect.centerx
            stick_cy = rect.centery - 20
            self._draw_simple_pose_figure(stick_cx, stick_cy, 60, pose)
            
            # Pose name
            name_surf = self.fonts["small"].render(pose["name"], True, Theme.TEXT_PRIMARY)
            name_rect = name_surf.get_rect(center=(rect.centerx, rect.bottom - 30))
            self.screen.blit(name_surf, name_rect)
    
    def _draw_simple_pose_figure(self, cx: int, cy: int, scale: int, pose_data: dict):
        """Draw a simplified stick figure representing a pose."""
        # This is a simplified representation - just draw a basic stick figure
        # In a full implementation, you'd use the keypoints to draw the actual pose
        
        # Head
        pygame.draw.circle(self.screen, Theme.TEXT_PRIMARY, (cx, cy - scale), scale // 5, 2)
        
        # Body
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy - scale * 0.8), (cx, cy + scale * 0.3), 2)
        
        # Get some keypoints to determine arm/leg positions
        keypoints = pose_data["keypoints"]
        
        # Arms (use first 6 keypoints for upper body)
        left_wrist = keypoints[4]
        right_wrist = keypoints[5]
        
        # Scale and position arms based on keypoint data
        arm_scale = scale * 0.8
        left_arm_x = cx + int(left_wrist["x"] * arm_scale)
        left_arm_y = cy + int(left_wrist["y"] * arm_scale * 0.5)
        right_arm_x = cx + int(right_wrist["x"] * arm_scale)
        right_arm_y = cy + int(right_wrist["y"] * arm_scale * 0.5)
        
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy - scale * 0.3), (left_arm_x, left_arm_y), 2)
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy - scale * 0.3), (right_arm_x, right_arm_y), 2)
        
        # Legs (simplified)
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy + scale * 0.3), 
                        (cx - scale * 0.3, cy + scale * 0.8), 2)
        pygame.draw.line(self.screen, Theme.TEXT_PRIMARY, (cx, cy + scale * 0.3), 
                        (cx + scale * 0.3, cy + scale * 0.8), 2)
    
    def _draw_quiz_feedback(self):
        """Draw feedback after quiz answer."""
        self._draw_background()
        
        color = Theme.SUCCESS if self.feedback_correct else Theme.DANGER
        msg_surf = self.fonts["huge"].render(self.feedback_message, True, color)
        msg_rect = msg_surf.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2))
        self.screen.blit(msg_surf, msg_rect)
    
    def _draw_quiz_game_over(self, correct: int, total: int):
        """Draw quiz mode game over screen."""
        self._draw_background()
        
        title_surf = self.fonts["huge"].render("Quiz Complete!", True, Theme.GOLD)
        title_rect = title_surf.get_rect(center=(Theme.WIDTH // 2, 150))
        self.screen.blit(title_surf, title_rect)
        
        accuracy = (correct / total * 100) if total > 0 else 0
        
        stats = [
            f"Correct: {correct}/{total}",
            f"Accuracy: {accuracy:.1f}%"
        ]
        
        y = 300
        for stat in stats:
            text_surf = self.fonts["subtitle"].render(stat, True, Theme.TEXT_PRIMARY)
            text_rect = text_surf.get_rect(center=(Theme.WIDTH // 2, y))
            self.screen.blit(text_surf, text_rect)
            y += 60
        
        exit_surf = self.fonts["body"].render("Press ESC to exit", True, Theme.TEXT_MUTED)
        exit_rect = exit_surf.get_rect(center=(Theme.WIDTH // 2, 550))
        self.screen.blit(exit_surf, exit_rect)

    def run(self) -> dict:
        """Execute game loop and return metrics."""
        self._init_pygame()
        
        # Check if we should use quiz mode
        use_quiz_mode = False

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

                # Update
                self._update(dt)
                
                # Check if camera failed and we need quiz mode
                if self.state == self.STATE_GAME_OVER and not self.camera_available and self.poses_attempted == 0:
                    use_quiz_mode = True
                    break

                # Draw
                if self.state == self.STATE_READY:
                    self._draw_ready_screen()
                elif self.state == self.STATE_GAME_OVER:
                    self._draw_game_over()
                elif self.state == self.STATE_SUCCESS:
                    self._draw_background()
                    self._draw_hud()
                    
                    # Success message
                    success_surf = self.fonts["huge"].render("Success!", True, Theme.SUCCESS)
                    success_rect = success_surf.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2))
                    self.screen.blit(success_surf, success_rect)
                elif self.state == self.STATE_TIMEOUT:
                    self._draw_background()
                    self._draw_hud()
                    
                    # Timeout message
                    timeout_surf = self.fonts["title"].render("Time's Up!", True, Theme.DANGER)
                    timeout_rect = timeout_surf.get_rect(center=(Theme.WIDTH // 2, Theme.HEIGHT // 2))
                    self.screen.blit(timeout_surf, timeout_rect)
                else:  # PLAYING
                    self._draw_background()
                    self._draw_hud()
                    self._draw_target_pose()
                    self._draw_camera_feed()
                    
                    # Similarity meter
                    self.similarity_meter.draw(self.screen, self.fonts)

                pygame.display.flip()
            
            # If camera failed, run quiz mode
            if use_quiz_mode:
                self.running = True
                self.ready_timer = 2.0
                return self._fallback_quiz_mode()

            # Calculate final metrics (camera mode)
            avg_similarity = (sum(self.similarity_scores) / len(self.similarity_scores) * 100) if self.similarity_scores else 0
            accuracy = (self.poses_matched / self.poses_attempted * 100) if self.poses_attempted > 0 else 0

            return {
                "poses_attempted": self.poses_attempted,
                "poses_matched": self.poses_matched,
                "avg_similarity": round(avg_similarity, 1),
                "best_similarity": round(self.best_similarity * 100, 1),
                "accuracy": round(accuracy, 1)
            }
        finally:
            # Always release camera, even on crash
            self.release_camera()
            pygame.quit()


def run(child_id: str = "") -> dict:
    """Entry point for Pose Matching module.
    
    Args:
        child_id: Unique identifier for the child playing
        
    Returns:
        Metrics dictionary with game statistics
    """
    game = PoseGame(child_id)
    return game.run()


if __name__ == "__main__":
    metrics = run("test_child")
    print("\n=== Pose Matching Results ===")
    for key, value in metrics.items():
        print(f"{key}: {value}")
