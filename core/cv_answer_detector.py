"""
CVAnswerDetector — Camera-Based MCQ Answer Selection System
=============================================================
Reusable CV module for selecting MCQ answers using hand gestures
detected via the webcam. Works with any Pygame-based MCQ module.

The child points at an option with their index finger (hovering),
and closes their fist or pinches to confirm the selection.

Uses the shared CameraManager singleton to avoid camera conflicts.

Usage:
    from core.cv_answer_detector import CVAnswerDetector

    detector = CVAnswerDetector()
    detector.start()

    # In game loop:
    detector.update()
    cursor = detector.get_cursor()       # (x, y) in game coords
    if detector.is_selecting():           # True when fist/pinch
        selected_index = detector.check_option_hit(option_rects)

    detector.stop()
"""

import time
import threading
from typing import Optional, Tuple, List

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

try:
    from cvzone.HandTrackingModule import HandDetector
    HAND_TRACKING_AVAILABLE = True
except ImportError:
    HAND_TRACKING_AVAILABLE = False


class CVAnswerDetector:
    """Camera-based hand gesture detector for selecting MCQ answers.

    Provides a cursor position (from index finger tip) and selection
    signal (from pinch gesture) that can be mapped to any Pygame Rect
    based MCQ layout.

    Tuned for young children (ages 3-7) with small hands:
    - Cursor smoothing to reduce jitter from shaky/small hands
    - Generous pinch threshold to avoid false positives
    - Hold-to-confirm debounce to prevent accidental selections
    - Relaxed detection confidence for varied hand sizes

    Args:
        game_width: Target game window width for coordinate mapping.
        game_height: Target game window height for coordinate mapping.
        detection_confidence: Hand detection confidence (0.0-1.0).
        pinch_threshold: Max distance (px) between thumb+index tips for "select".
        hover_time: Seconds to hover before auto-selecting (0 = disabled).
        show_camera_window: Whether to show a separate OpenCV camera feed window.
        camera_window_name: Title for the camera feed window.
        cursor_smoothing: Smoothing factor (0.0-1.0). Higher = smoother but laggier.
                          0.6 is a good balance for small hands. 0.0 = no smoothing.
        pinch_hold_time: Seconds the pinch must be held before confirming selection.
                         Prevents accidental taps. 0.0 = instant (legacy behavior).
    """

    def __init__(
        self,
        game_width: int = 1024,
        game_height: int = 768,
        detection_confidence: float = 0.7,
        pinch_threshold: int = 45,
        hover_time: float = 0.0,
        show_camera_window: bool = True,
        camera_window_name: str = "Hand Tracking - Answer Selector",
        cursor_smoothing: float = 0.55,
        pinch_hold_time: float = 0.35,
    ):
        self.game_width = game_width
        self.game_height = game_height
        self.detection_confidence = detection_confidence
        self.pinch_threshold = pinch_threshold
        self.hover_time = hover_time
        self.show_camera_window = show_camera_window
        self.camera_window_name = camera_window_name
        self.cursor_smoothing = max(0.0, min(1.0, cursor_smoothing))
        self.pinch_hold_time = max(0.0, pinch_hold_time)

        # State
        self._cursor: Optional[Tuple[int, int]] = None
        self._raw_cursor: Optional[Tuple[int, int]] = None  # unsmoothed position
        self._is_selecting = False
        self._hand_detected = False
        self._pinch_distance = 0.0
        self._fingers_up: list = []

        # Pinch hold-to-confirm debounce
        self._pinch_active = False          # raw pinch gesture detected this frame
        self._pinch_hold_start: float = 0.0 # when continuous pinch started
        self._pinch_confirmed = False       # held long enough to count

        # Hover-to-select tracking
        self._hover_target: Optional[int] = None  # index of hovered option
        self._hover_start: float = 0.0
        self._hover_confirmed = False

        # Toast notification system (for "Try Again!", "Correct!" etc.)
        self._toast_message = ""
        self._toast_color: Tuple[int, int, int] = (255, 100, 120)
        self._toast_bg_color: Tuple[int, int, int] = (60, 20, 30)
        self._toast_timer = 0.0
        self._toast_duration = 2.0

        # Camera
        self._camera = None
        self._cam_manager = None
        self._detector = None
        self._running = False
        self._frame: Optional[np.ndarray] = None
        self._frame_lock = threading.Lock()

        # Camera resolution (used for coordinate mapping)
        self._cam_width = 640
        self._cam_height = 480

    @property
    def available(self) -> bool:
        """Check if CV hand tracking dependencies are available."""
        return CV2_AVAILABLE and HAND_TRACKING_AVAILABLE

    def start(self) -> bool:
        """Initialize camera and hand detector.

        Returns:
            True if camera and detector initialized successfully.
        """
        if not self.available:
            print("[CVAnswer] Hand tracking dependencies not available")
            return False

        try:
            # Try CameraManager singleton first
            try:
                from core.camera_manager import CameraManager
                self._cam_manager = CameraManager.get_instance(
                    camera_id=0, width=640, height=480
                )
                if self._cam_manager.is_opened():
                    self._cam_width, self._cam_height = self._cam_manager.get_resolution()
                    print(f"[CVAnswer] Camera via CameraManager: {self._cam_width}x{self._cam_height}")
                else:
                    self._cam_manager = None
            except Exception as e:
                print(f"[CVAnswer] CameraManager failed: {e}, using direct cv2")
                self._cam_manager = None

            # Fallback to direct OpenCV
            if self._cam_manager is None:
                self._camera = cv2.VideoCapture(0)
                if not self._camera.isOpened():
                    print("[CVAnswer] Failed to open camera")
                    return False
                self._camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self._camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                self._cam_width = int(self._camera.get(cv2.CAP_PROP_FRAME_WIDTH))
                self._cam_height = int(self._camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
                print(f"[CVAnswer] Camera via cv2: {self._cam_width}x{self._cam_height}")

            # Initialize hand detector
            self._detector = HandDetector(
                detectionCon=self.detection_confidence,
                maxHands=1
            )

            self._running = True

            if self.show_camera_window:
                cv2.namedWindow(self.camera_window_name, cv2.WINDOW_NORMAL)
                cv2.resizeWindow(self.camera_window_name, 480, 360)

            print("[CVAnswer] Hand tracking started")
            return True

        except Exception as e:
            print(f"[CVAnswer] Initialization error: {e}")
            return False

    def stop(self):
        """Release camera and cleanup."""
        self._running = False

        if self._camera is not None:
            try:
                self._camera.release()
            except Exception:
                pass
            self._camera = None

        if self._cam_manager is not None:
            try:
                from core.camera_manager import CameraManager
                CameraManager.reset_instance()
            except Exception:
                pass
            self._cam_manager = None

        try:
            cv2.destroyWindow(self.camera_window_name)
        except Exception:
            pass

        self._detector = None
        print("[CVAnswer] Hand tracking stopped")

    def _get_frame(self) -> Optional[np.ndarray]:
        """Get a frame from the camera source."""
        if self._cam_manager is not None:
            return self._cam_manager.get_frame()
        elif self._camera is not None:
            ret, frame = self._camera.read()
            return frame if ret else None
        return None

    def _smooth_cursor(self, raw_x: int, raw_y: int) -> Tuple[int, int]:
        """Apply exponential moving average smoothing to cursor position.

        This dramatically reduces jitter from shaky/small kid hands while
        keeping the cursor responsive enough for intentional movement.

        Args:
            raw_x: Unsmoothed x coordinate in game space.
            raw_y: Unsmoothed y coordinate in game space.

        Returns:
            Smoothed (x, y) cursor position.
        """
        if self.cursor_smoothing <= 0 or self._cursor is None:
            return (raw_x, raw_y)

        alpha = self.cursor_smoothing
        prev_x, prev_y = self._cursor
        smooth_x = int(prev_x * alpha + raw_x * (1 - alpha))
        smooth_y = int(prev_y * alpha + raw_y * (1 - alpha))
        return (smooth_x, smooth_y)

    def _update_pinch_debounce(self, raw_pinch_active: bool) -> bool:
        """Apply hold-to-confirm debounce on pinch gesture.

        Requires the pinch to be held continuously for `pinch_hold_time`
        seconds before confirming the selection. This prevents kids from
        accidentally triggering selections with brief finger twitches.

        Args:
            raw_pinch_active: Whether a raw pinch gesture is detected this frame.

        Returns:
            True if the pinch has been held long enough to confirm.
        """
        if self.pinch_hold_time <= 0:
            # No debounce — instant mode
            return raw_pinch_active

        now = time.time()

        if raw_pinch_active:
            if not self._pinch_active:
                # Pinch just started — begin the hold timer
                self._pinch_hold_start = now
                self._pinch_confirmed = False
            elif not self._pinch_confirmed and (now - self._pinch_hold_start) >= self.pinch_hold_time:
                # Held long enough — confirm!
                self._pinch_confirmed = True
        else:
            # Pinch released — reset
            self._pinch_confirmed = False
            self._pinch_hold_start = 0.0

        self._pinch_active = raw_pinch_active
        return self._pinch_confirmed

    def update(self):
        """Process one camera frame and update cursor/selection state.

        Call this once per game loop iteration.
        """
        if not self._running or self._detector is None:
            return

        frame = self._get_frame()
        if frame is None:
            return

        # Mirror the frame for natural interaction
        frame = cv2.flip(frame, 1)

        # Detect hands
        hands, frame = self._detector.findHands(frame, flipType=False)

        if hands:
            self._hand_detected = True
            hand = hands[0]
            lmList = hand['lmList']

            # Index finger tip = landmark 8 — slice to 2D (lmList has [x, y, z])
            index_tip = lmList[8][:2]

            # Map camera coordinates to game coordinates
            raw_x = int(index_tip[0] * self.game_width / self._cam_width)
            raw_y = int(index_tip[1] * self.game_height / self._cam_height)

            # Clamp to game bounds
            raw_x = max(0, min(self.game_width - 1, raw_x))
            raw_y = max(0, min(self.game_height - 1, raw_y))

            # Apply cursor smoothing for kid-friendly stability
            self._raw_cursor = (raw_x, raw_y)
            game_x, game_y = self._smooth_cursor(raw_x, raw_y)
            self._cursor = (game_x, game_y)

            # ── GESTURE DETECTION (kid-friendly) ──
            # Only use deliberate pinch gestures (thumb-to-index).
            # Removed fist detection because kids naturally make loose
            # fists, causing constant false-positive selections.

            # Strategy 1 (PRIMARY): Thumb-Index pinch distance
            # Uses thumb tip (landmark 4) and index tip (landmark 8)
            # This keeps the index finger pointing so cursor stays accurate
            # Must slice to 2D — lmList has [x, y, z] but findDistance expects (x, y)
            pinch_select = False
            try:
                thumb_tip = tuple(lmList[4][:2])   # thumb tip (x, y)
                idx_tip = tuple(lmList[8][:2])     # index tip (x, y)
                length, info, frame = self._detector.findDistance(thumb_tip, idx_tip, frame)
                self._pinch_distance = length
                pinch_select = length < self.pinch_threshold
            except Exception as e:
                self._pinch_distance = 999
                pinch_select = False

            # Strategy 2 (SECONDARY): Index+Middle finger pinch distance
            # Use a tighter threshold (70% of pinch_threshold) to avoid
            # false positives — kids' index+middle fingers are naturally close
            idx_mid_select = False
            try:
                p1 = tuple(lmList[8][:2])   # index tip
                p2 = tuple(lmList[12][:2])  # middle tip
                idx_mid_dist, _, frame = self._detector.findDistance(p1, p2, frame)
                idx_mid_select = idx_mid_dist < (self.pinch_threshold * 0.7)
            except Exception:
                idx_mid_select = False

            # Get finger state for debug display (but don't use fist as selection)
            try:
                self._fingers_up = self._detector.fingersUp(hand)
            except Exception:
                self._fingers_up = [1, 1, 1, 1, 1]

            # Combine raw gesture: select if thumb-index OR tight index-middle
            raw_gesture = pinch_select or idx_mid_select

            # Apply hold-to-confirm debounce — prevents accidental taps
            self._is_selecting = self._update_pinch_debounce(raw_gesture)

            # Draw cursor indicator on camera frame
            cursor_color = (0, 255, 0) if self._is_selecting else (0, 255, 255)
            holding_color = (0, 180, 255) if (raw_gesture and not self._is_selecting) else cursor_color
            cv2.circle(
                frame,
                (int(index_tip[0]), int(index_tip[1])),
                15, holding_color, 3
            )

            # Draw hold-to-confirm progress ring when pinching but not yet confirmed
            if raw_gesture and not self._is_selecting and self.pinch_hold_time > 0:
                hold_elapsed = time.time() - self._pinch_hold_start
                hold_progress = min(1.0, hold_elapsed / self.pinch_hold_time)
                end_angle = int(360 * hold_progress)
                cv2.ellipse(
                    frame,
                    (int(index_tip[0]), int(index_tip[1])),
                    (22, 22), 0, -90, -90 + end_angle,
                    (0, 255, 100), 3
                )

            # Draw status text
            if self._is_selecting:
                status = "SELECTING!"
            elif raw_gesture:
                status = "Hold to select..."
            else:
                status = "Point to answer"
            cv2.putText(
                frame, status, (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, cursor_color, 2
            )

            # Show debug info
            method = ""
            if pinch_select: method = "thumb-index"
            elif idx_mid_select: method = "index-middle"
            fingers_str = str(self._fingers_up) if self._fingers_up else "?"
            cv2.putText(
                frame, f"Fingers: {fingers_str}", (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
            )
            cv2.putText(
                frame, f"Thumb-Index: {int(self._pinch_distance)}px (thr: {self.pinch_threshold})", (20, 105),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 2
            )
            if method:
                cv2.putText(
                    frame, f"Method: {method}", (20, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
                )
            cv2.putText(
                frame, f"Game: ({game_x}, {game_y})", (20, 155),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 2
            )

        else:
            self._hand_detected = False
            self._cursor = None
            self._raw_cursor = None
            self._is_selecting = False
            self._pinch_distance = 0
            self._fingers_up = []
            # Reset debounce when hand is lost
            self._pinch_active = False
            self._pinch_confirmed = False
            self._pinch_hold_start = 0.0

            cv2.putText(
                frame, "Show your hand!", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
            )
            cv2.putText(
                frame, "Point at answer to select", (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
            )

        # Show camera feed in separate window
        if self.show_camera_window and self._running:
            try:
                cv2.imshow(self.camera_window_name, frame)
                cv2.waitKey(1)
            except Exception:
                pass

        with self._frame_lock:
            self._frame = frame

    def get_cursor(self) -> Optional[Tuple[int, int]]:
        """Get current cursor position in game coordinates.

        Returns:
            (x, y) tuple or None if no hand detected.
        """
        return self._cursor

    def is_selecting(self) -> bool:
        """Check if the user is making a selection gesture.

        Returns:
            True if pinch/fist gesture detected.
        """
        return self._is_selecting

    def is_hand_detected(self) -> bool:
        """Check if a hand is currently visible."""
        return self._hand_detected

    def get_pinch_distance(self) -> float:
        """Get the raw pinch distance for custom thresholding."""
        return self._pinch_distance

    def check_option_hit(
        self,
        option_rects: list,
    ) -> int:
        """Check which option rect the cursor is hovering over.

        Args:
            option_rects: List of pygame.Rect (or compatible) for each option.

        Returns:
            Index of the hovered option, or -1 if none.
        """
        if self._cursor is None:
            return -1

        for i, rect in enumerate(option_rects):
            if hasattr(rect, 'collidepoint'):
                if rect.collidepoint(self._cursor):
                    return i
            else:
                # Fallback for tuple (x, y, w, h)
                rx, ry, rw, rh = rect
                if (rx <= self._cursor[0] <= rx + rw and
                        ry <= self._cursor[1] <= ry + rh):
                    return i
        return -1

    def check_selection(
        self,
        option_rects: list,
    ) -> int:
        """Check if user is selecting (pinching over) an option.

        Combines cursor position check with selection gesture.

        Args:
            option_rects: List of pygame.Rect for each option.

        Returns:
            Index of the selected option, or -1 if no selection.
        """
        if not self._is_selecting:
            return -1

        return self.check_option_hit(option_rects)

    def update_hover_timer(
        self,
        option_rects: list,
        dt: float,
    ) -> int:
        """Track hover time over options for hover-to-select mode.

        Args:
            option_rects: List of option rects.
            dt: Delta time since last frame.

        Returns:
            Index of option selected by hover timeout, or -1.
        """
        if self.hover_time <= 0:
            return -1

        hovered = self.check_option_hit(option_rects)

        if hovered >= 0:
            if self._hover_target == hovered:
                # Same target — accumulate time
                elapsed = time.time() - self._hover_start
                if elapsed >= self.hover_time:
                    self._hover_target = None
                    self._hover_start = 0
                    return hovered
            else:
                # New target
                self._hover_target = hovered
                self._hover_start = time.time()
        else:
            self._hover_target = None
            self._hover_start = 0

        return -1

    def get_hover_progress(self) -> Tuple[int, float]:
        """Get hover progress for visual feedback.

        Returns:
            (hovered_index, progress_0_to_1) or (-1, 0.0).
        """
        if self._hover_target is None or self.hover_time <= 0:
            return (-1, 0.0)

        elapsed = time.time() - self._hover_start
        progress = min(1.0, elapsed / self.hover_time)
        return (self._hover_target, progress)

    def draw_cursor_on_surface(self, surface, cursor_radius: int = 12):
        """Draw the hand cursor on a Pygame surface.

        Args:
            surface: Pygame surface to draw on.
            cursor_radius: Radius of cursor circle.
        """
        try:
            import pygame
        except ImportError:
            return

        if self._cursor is None:
            return

        x, y = self._cursor

        # Outer ring
        if self._is_selecting:
            color = (100, 255, 150)  # Green when confirmed selection
            pygame.draw.circle(surface, color, (x, y), cursor_radius + 4, 3)
            pygame.draw.circle(surface, color, (x, y), cursor_radius - 2)

            # "SELECT" label
            try:
                font = pygame.font.SysFont("Arial", 14, bold=True)
                label = font.render("SELECT", True, color)
                surface.blit(label, label.get_rect(center=(x, y - cursor_radius - 15)))
            except Exception:
                pass
        elif self._pinch_active and not self._pinch_confirmed and self.pinch_hold_time > 0:
            # Pinch started but not yet confirmed — show hold progress
            import math
            hold_color = (100, 220, 255)  # Cyan while holding
            pygame.draw.circle(surface, hold_color, (x, y), cursor_radius, 3)
            pygame.draw.circle(surface, hold_color, (x, y), 4)

            # Progress arc around cursor
            hold_elapsed = time.time() - self._pinch_hold_start
            hold_progress = min(1.0, hold_elapsed / self.pinch_hold_time)
            arc_radius = cursor_radius + 8
            end_angle = -math.pi / 2 + hold_progress * 2 * math.pi
            rect = pygame.Rect(
                x - arc_radius, y - arc_radius,
                arc_radius * 2, arc_radius * 2
            )
            pygame.draw.arc(
                surface, (100, 255, 150), rect,
                -math.pi / 2, end_angle, 4
            )

            # "Hold..." label
            try:
                font = pygame.font.SysFont("Arial", 12, bold=True)
                label = font.render("Hold...", True, hold_color)
                surface.blit(label, label.get_rect(center=(x, y - cursor_radius - 15)))
            except Exception:
                pass
        else:
            color = (100, 200, 255)  # Blue when hovering
            pygame.draw.circle(surface, color, (x, y), cursor_radius, 3)
            pygame.draw.circle(surface, color, (x, y), 4)

        # Hover progress ring (for hover-to-select mode)
        if self.hover_time > 0:
            hover_idx, progress = self.get_hover_progress()
            if hover_idx >= 0 and progress > 0:
                import math
                arc_radius = cursor_radius + 8
                end_angle = -math.pi / 2 + progress * 2 * math.pi
                rect = pygame.Rect(
                    x - arc_radius, y - arc_radius,
                    arc_radius * 2, arc_radius * 2
                )
                pygame.draw.arc(
                    surface, (255, 210, 70), rect,
                    -math.pi / 2, end_angle, 3
                )

    def draw_no_hand_warning(self, surface):
        """Draw a 'show your hand' warning on the Pygame surface."""
        try:
            import pygame
        except ImportError:
            return

        if not self._running:
            return

        if not self._hand_detected:
            try:
                font = pygame.font.SysFont("Arial", 20, bold=True)
                text = font.render("✋ Show your hand to the camera!", True, (255, 100, 120))
                rect = text.get_rect(center=(self.game_width // 2, self.game_height - 35))
                surface.blit(text, rect)
            except Exception:
                pass

    def show_toast(self, message: str, color: Tuple[int, int, int] = (255, 100, 120),
                   bg_color: Tuple[int, int, int] = None, duration: float = 2.0):
        """Show a toast notification on the game screen.

        Args:
            message: Text to display (e.g. 'Try Again!', 'Correct!').
            color: Text color RGB tuple.
            bg_color: Background color (auto-generated if None).
            duration: How long to display in seconds.
        """
        self._toast_message = message
        self._toast_color = color
        self._toast_bg_color = bg_color or (color[0] // 4, color[1] // 4, color[2] // 4)
        self._toast_timer = duration
        self._toast_duration = duration

    def draw_toast(self, surface, dt: float):
        """Draw the active toast notification on the Pygame surface.

        Call this every frame in the game loop.

        Args:
            surface: Pygame surface to draw on.
            dt: Delta time since last frame.
        """
        if self._toast_timer <= 0:
            return

        self._toast_timer -= dt

        try:
            import pygame
        except ImportError:
            return

        # Calculate alpha for fade in/out
        elapsed = self._toast_duration - self._toast_timer
        fade_in = min(1.0, elapsed / 0.3) if elapsed < 0.3 else 1.0
        fade_out = min(1.0, self._toast_timer / 0.3) if self._toast_timer < 0.3 else 1.0
        alpha = int(255 * fade_in * fade_out)

        if alpha <= 0:
            return

        try:
            font_large = pygame.font.SysFont("Arial", 42, bold=True)
            font_sub = pygame.font.SysFont("Arial", 20)
        except Exception:
            return

        text_surf = font_large.render(self._toast_message, True, self._toast_color)
        text_rect = text_surf.get_rect(center=(self.game_width // 2, self.game_height // 2))

        # Draw semi-transparent background panel
        panel_w = text_rect.width + 80
        panel_h = text_rect.height + 50
        panel_x = (self.game_width - panel_w) // 2
        panel_y = (self.game_height - panel_h) // 2

        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        bg_r, bg_g, bg_b = self._toast_bg_color
        pygame.draw.rect(panel, (bg_r, bg_g, bg_b, min(220, alpha)),
                         (0, 0, panel_w, panel_h), border_radius=18)
        # Colored border
        border_r, border_g, border_b = self._toast_color
        pygame.draw.rect(panel, (border_r, border_g, border_b, min(200, alpha)),
                         (0, 0, panel_w, panel_h), 3, border_radius=18)

        surface.blit(panel, (panel_x, panel_y))

        # Draw main text
        text_alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        text_alpha_surf.blit(text_surf, (0, 0))
        text_alpha_surf.set_alpha(alpha)
        surface.blit(text_alpha_surf, text_rect)

        # Draw subtle sub-text for wrong answers
        if "try" in self._toast_message.lower() or "oops" in self._toast_message.lower():
            sub_text = font_sub.render("Point at the right answer!", True,
                                       (200, 200, 220))
            sub_rect = sub_text.get_rect(center=(self.game_width // 2,
                                                  self.game_height // 2 + 35))
            sub_alpha = pygame.Surface(sub_text.get_size(), pygame.SRCALPHA)
            sub_alpha.blit(sub_text, (0, 0))
            sub_alpha.set_alpha(alpha)
            surface.blit(sub_alpha, sub_rect)

    def get_camera_surface_for_pygame(self, target_size: Tuple[int, int] = (320, 240)):
        """Get the current camera frame as a Pygame surface.

        Useful for embedding the camera feed inside the game window.

        Args:
            target_size: (width, height) to resize the frame to.

        Returns:
            pygame.Surface or None.
        """
        try:
            import pygame
        except ImportError:
            return None

        with self._frame_lock:
            frame = self._frame

        if frame is None:
            return None

        try:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(frame_rgb, target_size)
            return pygame.surfarray.make_surface(frame_resized.swapaxes(0, 1))
        except Exception:
            return None
