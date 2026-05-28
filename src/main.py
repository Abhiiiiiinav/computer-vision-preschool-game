"""
Main Entry Point — Interactive Vision-Based Educational Game System
====================================================================
Runs the full pipeline: Camera → Detection → Grid → Game → Feedback

Usage:
    python src/main.py                          # Full game (requires camera)
    python src/main.py --test-camera            # Test camera only
    python src/main.py --simulate               # Simulate with mouse clicks (no camera)
    python src/main.py --calibrate              # Run calibration wizard
    python src/main.py --difficulty easy         # Set difficulty
    python src/main.py --category animals        # Set category
    python src/main.py --color green             # Detect green ball
    python src/main.py --no-audio               # Disable audio
"""

import argparse
import sys
import os
import time
import numpy as np

# Fix Windows console encoding for emoji/unicode characters
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

try:
    import cv2
except ImportError:
    print("[ERROR] OpenCV not installed. Run: pip install opencv-python")
    sys.exit(1)

from detection.ball_detector import BallDetector
from detection.ball_tracker import BallTracker
from detection.impact_detector import ImpactDetector
from calibration.grid_manager import GridManager
from calibration.calibration_manager import CalibrationManager
from game.question_engine import QuestionEngine
from game.score_manager import ScoreManager
from ui.feedback_renderer import FeedbackRenderer
from ui.audio_manager import AudioManager


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Interactive Vision-Based Educational Game System"
    )
    parser.add_argument("--test-camera", action="store_true",
                        help="Test camera capture only")
    parser.add_argument("--simulate", action="store_true",
                        help="Legacy OpenCV simulation (mouse clicks, no camera)")
    parser.add_argument("--pygame", action="store_true",
                        help="Pygame game window (default simulation mode)")
    parser.add_argument("--calibrate", action="store_true",
                        help="Run calibration wizard")
    parser.add_argument("--difficulty", choices=["easy", "medium", "hard"],
                        default="medium", help="Game difficulty (default: medium)")
    parser.add_argument("--category",
                        choices=["colors", "animals", "fruits", "vegetables", "all"],
                        default="all", help="Question category (default: all)")
    parser.add_argument("--color", choices=["red", "green", "blue", "yellow"],
                        default="red", help="Ball color to detect (default: red)")
    parser.add_argument("--camera", type=int, default=0,
                        help="Camera index (default: 0)")
    parser.add_argument("--no-audio", action="store_true",
                        help="Disable audio feedback")
    parser.add_argument("--questions", type=int, default=10,
                        help="Questions per session (default: 10)")
    return parser.parse_args()


# ────────────────────────────────────────────────────────────
# SIMULATION MODE — Play the game with mouse clicks (no camera)
# ────────────────────────────────────────────────────────────

def run_simulation(args: argparse.Namespace) -> None:
    """Run game simulation using mouse clicks instead of camera."""
    print("\n" + "=" * 60)
    print("  [GAME] SIMULATION MODE - Click on grid cells to answer")
    print("=" * 60)

    # Setup
    difficulty_grids = {"easy": (2, 2), "medium": (3, 3), "hard": (3, 3)}
    grid_size = difficulty_grids[args.difficulty]
    WINDOW_W, WINDOW_H = 800, 600
    GRID_MARGIN = 50

    grid = GridManager(
        rows=grid_size[0], cols=grid_size[1],
        width=WINDOW_W - 2 * GRID_MARGIN,
        height=WINDOW_H - 200,
        origin_x=GRID_MARGIN,
        origin_y=150
    )

    renderer = FeedbackRenderer(width=WINDOW_W, height=WINDOW_H)
    audio = AudioManager(enabled=not args.no_audio)

    questions = QuestionEngine(questions_dir="assets/questions")
    num_loaded = questions.load_questions(category=args.category, difficulty=args.difficulty)
    max_questions = min(args.questions, num_loaded)
    print(f"[INFO] Loaded {num_loaded} questions, playing {max_questions}")

    if num_loaded == 0:
        print("[ERROR] No questions found! Check assets/questions/ directory.")
        return

    scorer = ScoreManager()

    # Mouse callback
    click_pos = [None]

    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            click_pos[0] = (x, y)

    cv2.namedWindow("Educational Game - Simulation")
    cv2.setMouseCallback("Educational Game - Simulation", mouse_callback)

    questions_answered = 0
    feedback_cell = None
    correct_cell = None
    current_mapping = {}
    question_start_time = time.monotonic()
    points_earned = 0
    is_correct_feedback = False

    # Load first question
    current_q = questions.get_next_question()
    if current_q:
        current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)

    # Session states: READY, PLAYING, FEEDBACK, PAUSED, ENDED
    game_state = "READY"

    audio.play_game_start()
    print("\n[CONTROLS] Click = answer | p = pause | r = restart | q = quit\n")

    while True:
        # Create canvas
        canvas = renderer.create_canvas()

        # ── READY STATE ──
        if game_state == "READY":
            canvas = renderer.draw_ready_screen(
                canvas, category=args.category,
                difficulty=args.difficulty,
                total_questions=max_questions
            )

        # ── ENDED STATE ──
        elif game_state == "ENDED":
            stats = scorer.get_stats()
            canvas = renderer.draw_game_over(canvas, stats)

        # ── PAUSED STATE ──
        elif game_state == "PAUSED":
            # Draw the game underneath
            canvas = self._draw_game_frame(
                canvas, renderer, grid, current_q, current_mapping,
                questions, scorer, max_questions, args
            )
            canvas = renderer.draw_pause_overlay(canvas)

        # ── PLAYING / FEEDBACK STATE ──
        else:
            # Draw HUD
            progress = questions.get_progress()
            canvas = renderer.draw_hud(
                canvas, progress['current'], max_questions,
                scorer.get_score(), scorer.get_streak(),
                args.difficulty
            )

            # Draw question
            if current_q:
                q_text = current_q.get("question_text", "?")
                canvas = renderer.draw_question(canvas, q_text)

            # Draw grid
            canvas = grid.draw_grid(canvas, color=(200, 200, 200),
                                     thickness=2, show_labels=False)

            # Draw options in cells
            if current_q and current_mapping:
                options = current_q.get("options", [])
                canvas = renderer.draw_options_in_grid(
                    canvas, options, current_mapping, grid
                )

            # Draw feedback if active
            if game_state == "FEEDBACK" and feedback_cell is not None:
                canvas = renderer.draw_feedback(
                    canvas, is_correct_feedback, feedback_cell,
                    correct_cell, grid, points_earned
                )

            # Difficulty badge
            diff_colors = {"easy": (0, 200, 0), "medium": (0, 200, 255), "hard": (0, 0, 200)}
            cv2.putText(canvas, args.difficulty.upper(),
                        (WINDOW_W - 120, WINDOW_H - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, diff_colors[args.difficulty], 2)

        # Handle feedback timeout
        if game_state == "FEEDBACK" and not renderer.is_feedback_active(2.0):
            questions_answered += 1
            if questions_answered >= max_questions or not questions.has_more():
                game_state = "ENDED"
                stats = scorer.get_stats()
                audio.play_game_end()
                print(f"\n{'=' * 50}")
                print(f"  GAME OVER!")
                print(f"  Score: {stats['score']} | Accuracy: {stats['accuracy']}%")
                print(f"  Correct: {stats['correct']}/{stats['total']} | Best Streak: {stats['max_streak']}")
                print(f"{'=' * 50}")
                scorer.save_session(filepath="logs/")
                print("[INFO] Session saved to logs/")
            else:
                current_q = questions.get_next_question()
                current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)
                question_start_time = time.monotonic()
                game_state = "PLAYING"

        # Handle click
        if click_pos[0] is not None and game_state == "PLAYING":
            x, y = click_pos[0]
            cell = grid.get_cell(x, y)

            if cell is not None:
                row, col = cell
                cell_id = grid.get_cell_id(row, col)

                if cell_id in current_mapping:
                    answer_time = time.monotonic() - question_start_time
                    is_correct, opt_idx = questions.check_cell_answer(cell_id)
                    q_id = current_q.get("id", "") if current_q else ""

                    if is_correct:
                        points_earned = scorer.add_correct(answer_time=answer_time, question_id=q_id)
                        is_correct_feedback = True
                        audio.play_correct()
                        print(f"  [OK] CORRECT! +{points_earned} points (streak: {scorer.get_streak()})")
                    else:
                        scorer.add_incorrect(answer_time=answer_time, question_id=q_id)
                        is_correct_feedback = False
                        points_earned = 0
                        audio.play_incorrect()
                        correct_opt = questions.get_correct_option()
                        print(f"  [FAIL] Wrong! Correct answer was option {correct_opt}")

                    feedback_cell = cell
                    # Find correct cell for highlighting
                    correct_cell = None
                    for cid, oidx in current_mapping.items():
                        if oidx == questions.get_correct_option():
                            correct_cell = (cid // grid.cols, cid % grid.cols)
                            break

                    renderer.start_feedback(is_correct_feedback)
                    game_state = "FEEDBACK"

            click_pos[0] = None

        # Display
        cv2.imshow("Educational Game - Simulation", canvas)

        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'):
            break
        elif key == ord(' ') and game_state == "READY":
            game_state = "PLAYING"
            question_start_time = time.monotonic()
            print("\n[INFO] Game started!\n")
        elif key == ord('p'):
            if game_state == "PLAYING":
                game_state = "PAUSED"
                print("[INFO] Game paused")
            elif game_state == "PAUSED":
                game_state = "PLAYING"
                question_start_time = time.monotonic()
                print("[INFO] Game resumed")
        elif key == ord('r'):
            # Restart
            questions.reset()
            scorer.reset()
            questions_answered = 0
            current_q = questions.get_next_question()
            current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)
            question_start_time = time.monotonic()
            game_state = "READY"
            audio.play_game_start()
            print("\n[INFO] Game restarted!\n")
        elif key == ord('m'):
            audio.toggle_mute()

    audio.cleanup()
    cv2.destroyAllWindows()


# ────────────────────────────────────────────────────────────
# CAMERA GAME MODE — Full pipeline with live camera
# ────────────────────────────────────────────────────────────

def run_camera_game(args: argparse.Namespace) -> None:
    """Run the full camera-based game pipeline."""
    print("\n" + "=" * 60)
    print("  🎯 CAMERA GAME MODE — Throw ball at grid to answer!")
    print("=" * 60)

    from camera.camera_manager import CameraManager

    try:
        cam = CameraManager(camera_id=args.camera, width=1280, height=720)
    except RuntimeError as e:
        print(f"[ERROR] {e}")
        print("[INFO] Falling back to simulation mode...")
        run_simulation(args)
        return

    # Initialize modules
    detector = BallDetector(active_color=args.color)
    tracker = BallTracker()
    impact = ImpactDetector()
    calibrator = CalibrationManager()
    renderer = FeedbackRenderer(width=1280, height=720)
    audio = AudioManager(enabled=not args.no_audio)

    # Load or run calibration
    if not calibrator.load():
        print("[INFO] No calibration data found. Running calibration wizard...")
        frame = cam.read_frame()
        if frame is not None:
            if not calibrator.run_wizard(frame):
                print("[WARN] Calibration skipped — using raw coordinates")

    # Grid setup
    difficulty_grids = {"easy": (2, 2), "medium": (3, 3), "hard": (3, 3)}
    grid_size = difficulty_grids[args.difficulty]
    grid = GridManager(
        rows=grid_size[0], cols=grid_size[1],
        width=800, height=600
    )

    # Questions
    questions = QuestionEngine(questions_dir="assets/questions")
    num_loaded = questions.load_questions(category=args.category, difficulty=args.difficulty)
    max_questions = min(args.questions, num_loaded)

    if num_loaded == 0:
        print("[ERROR] No questions found!")
        cam.release()
        return

    scorer = ScoreManager()
    current_q = questions.get_next_question()
    current_mapping = questions.map_options_to_cells(grid.rows, grid.cols) if current_q else {}

    questions_answered = 0
    game_state = "PLAYING"
    question_start_time = time.monotonic()
    feedback_cell = None
    correct_cell = None
    points_earned = 0
    is_correct_feedback = False

    audio.play_game_start()
    print(f"[INFO] Playing {max_questions} questions | Category: {args.category} | Difficulty: {args.difficulty}")
    print("[CONTROLS] q=quit | p=pause/resume | r=restart | m=mute | c=recalibrate\n")

    while True:
        frame = cam.read_frame()
        if frame is None:
            continue

        # ── Detection pipeline ──
        if game_state == "PLAYING":
            result = detector.detect(frame)

            if result:
                centroid, radius, contour = result
                pos = tracker.update(centroid)
                velocity = tracker.get_velocity()

                # Draw detection
                frame = detector.draw_detection(frame, centroid, radius)
                frame = tracker.draw_trajectory(frame)

                # Check for impact
                if impact.check(velocity, pos):
                    impact_pos = impact.get_impact_position()
                    if impact_pos and calibrator.is_calibrated():
                        proj_pt = calibrator.transform_point(*impact_pos)
                        if proj_pt:
                            cell = grid.get_cell(*proj_pt)
                            if cell is not None:
                                row, col = cell
                                cell_id = grid.get_cell_id(row, col)

                                if cell_id in current_mapping:
                                    answer_time = time.monotonic() - question_start_time
                                    is_correct, opt_idx = questions.check_cell_answer(cell_id)
                                    q_id = current_q.get("id", "") if current_q else ""

                                    if is_correct:
                                        points_earned = scorer.add_correct(
                                            answer_time=answer_time, question_id=q_id)
                                        is_correct_feedback = True
                                        audio.play_correct()
                                        print(f"  ✅ CORRECT! +{points_earned} pts")
                                    else:
                                        scorer.add_incorrect(
                                            answer_time=answer_time, question_id=q_id)
                                        is_correct_feedback = False
                                        points_earned = 0
                                        audio.play_incorrect()
                                        print(f"  ❌ Wrong!")

                                    feedback_cell = cell
                                    for cid, oidx in current_mapping.items():
                                        if oidx == questions.get_correct_option():
                                            correct_cell = (cid // grid.cols, cid % grid.cols)
                                            break

                                    renderer.start_feedback(is_correct_feedback)
                                    game_state = "FEEDBACK"
            else:
                tracker.update(None)

        # ── Draw game overlay on camera frame ──
        # HUD
        progress = questions.get_progress()
        frame = renderer.draw_hud(
            frame, progress['current'], max_questions,
            scorer.get_score(), scorer.get_streak(), args.difficulty
        )

        # Grid overlay (in camera space via inverse transform)
        if calibrator.is_calibrated():
            frame = calibrator.draw_calibration_overlay(frame, show_grid=True)

        # Feedback overlay
        if game_state == "FEEDBACK" and feedback_cell is not None:
            if not renderer.is_feedback_active(2.0):
                questions_answered += 1
                if questions_answered >= max_questions or not questions.has_more():
                    game_state = "ENDED"
                    audio.play_game_end()
                    stats = scorer.get_stats()
                    print(f"\n  GAME OVER! Score: {stats['score']}")
                    scorer.save_session(filepath="logs/")
                else:
                    current_q = questions.get_next_question()
                    current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)
                    question_start_time = time.monotonic()
                    game_state = "PLAYING"

        if game_state == "PAUSED":
            frame = renderer.draw_pause_overlay(frame)

        if game_state == "ENDED":
            stats = scorer.get_stats()
            frame = renderer.draw_game_over(frame, stats)

        # Show camera info
        cv2.putText(frame, f"FPS: {cam.get_fps():.0f}", (10, frame.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        cv2.imshow("Educational Game - Camera", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('p'):
            if game_state == "PLAYING":
                game_state = "PAUSED"
            elif game_state == "PAUSED":
                game_state = "PLAYING"
        elif key == ord('r'):
            questions.reset()
            scorer.reset()
            questions_answered = 0
            current_q = questions.get_next_question()
            current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)
            question_start_time = time.monotonic()
            game_state = "PLAYING"
            audio.play_game_start()
        elif key == ord('m'):
            audio.toggle_mute()
        elif key == ord('c'):
            frame = cam.read_frame()
            if frame is not None:
                calibrator.run_wizard(frame)

    cam.release()
    audio.cleanup()
    cv2.destroyAllWindows()


# ────────────────────────────────────────────────────────────
# COLOR DROPDOWN UI COMPONENT
# ────────────────────────────────────────────────────────────

class ColorDropdown:
    """Clickable dropdown for selecting ball detection color.

    Renders a styled dropdown on an OpenCV frame with color swatches.
    """

    # BGR color values for each detection color
    COLOR_BGR = {
        "red":    (0, 0, 220),
        "green":  (0, 200, 0),
        "blue":   (220, 120, 0),
        "yellow": (0, 220, 220),
    }

    def __init__(self, colors: list, initial_color: str = "red",
                 x: int = 0, y: int = 10):
        self.colors = colors
        self.selected = initial_color
        self.expanded = False

        # Layout constants
        self.x = x          # will be right-aligned, set dynamically
        self.y = y
        self.width = 200
        self.item_height = 40
        self.header_height = 44
        self.swatch_radius = 12
        self.padding = 12
        self.corner_radius = 8

    def _get_header_rect(self, frame_w: int):
        """Get the header bounding box (x1, y1, x2, y2)."""
        x1 = frame_w - self.width - self.padding
        y1 = self.y
        x2 = frame_w - self.padding
        y2 = self.y + self.header_height
        return x1, y1, x2, y2

    def _get_item_rect(self, frame_w: int, index: int):
        """Get the bounding box for a dropdown item."""
        x1 = frame_w - self.width - self.padding
        y1 = self.y + self.header_height + index * self.item_height
        x2 = frame_w - self.padding
        y2 = y1 + self.item_height
        return x1, y1, x2, y2

    def handle_click(self, mx: int, my: int, frame_w: int) -> str | None:
        """Handle mouse click. Returns newly selected color or None.

        Args:
            mx, my: Click coordinates.
            frame_w: Frame width for right-aligning.

        Returns:
            Color name string if a new color was selected, else None.
        """
        hx1, hy1, hx2, hy2 = self._get_header_rect(frame_w)

        # Click on header → toggle expand/collapse
        if hx1 <= mx <= hx2 and hy1 <= my <= hy2:
            self.expanded = not self.expanded
            return None

        # Click on an item in the expanded list
        if self.expanded:
            for i, color in enumerate(self.colors):
                ix1, iy1, ix2, iy2 = self._get_item_rect(frame_w, i)
                if ix1 <= mx <= ix2 and iy1 <= my <= iy2:
                    self.selected = color
                    self.expanded = False
                    return color

            # Click outside → collapse
            self.expanded = False

        return None

    def draw(self, frame: np.ndarray) -> np.ndarray:
        """Draw the dropdown on the frame.

        Args:
            frame: BGR frame to draw on.

        Returns:
            Frame with dropdown drawn.
        """
        overlay = frame.copy()
        h, w = frame.shape[:2]
        hx1, hy1, hx2, hy2 = self._get_header_rect(w)

        # ── Header background (semi-transparent dark) ──
        cv2.rectangle(overlay, (hx1, hy1), (hx2, hy2), (40, 40, 40), -1)
        cv2.rectangle(overlay, (hx1, hy1), (hx2, hy2), (100, 100, 100), 2)

        # Color swatch in header
        swatch_cx = hx1 + 24
        swatch_cy = (hy1 + hy2) // 2
        bgr = self.COLOR_BGR.get(self.selected, (200, 200, 200))
        cv2.circle(overlay, (swatch_cx, swatch_cy), self.swatch_radius, bgr, -1)
        cv2.circle(overlay, (swatch_cx, swatch_cy), self.swatch_radius, (255, 255, 255), 2)

        # Selected color text
        cv2.putText(overlay, self.selected.upper(),
                    (swatch_cx + 22, swatch_cy + 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Expand/collapse arrow
        arrow_x = hx2 - 24
        arrow_y = swatch_cy
        if self.expanded:
            # Up arrow ▲
            pts = np.array([
                [arrow_x, arrow_y + 5],
                [arrow_x - 7, arrow_y - 5],
                [arrow_x + 7, arrow_y - 5]
            ], np.int32)
        else:
            # Down arrow ▼
            pts = np.array([
                [arrow_x, arrow_y - 5],
                [arrow_x - 7, arrow_y + 5],
                [arrow_x + 7, arrow_y + 5]
            ], np.int32)
        cv2.fillPoly(overlay, [pts], (200, 200, 200))

        # ── Dropdown items (when expanded) ──
        if self.expanded:
            for i, color in enumerate(self.colors):
                ix1, iy1, ix2, iy2 = self._get_item_rect(w, i)

                # Background — highlight selected item
                if color == self.selected:
                    bg_color = (60, 60, 60)
                else:
                    bg_color = (30, 30, 30)
                cv2.rectangle(overlay, (ix1, iy1), (ix2, iy2), bg_color, -1)
                cv2.rectangle(overlay, (ix1, iy1), (ix2, iy2), (80, 80, 80), 1)

                # Color swatch
                item_swatch_cx = ix1 + 24
                item_swatch_cy = (iy1 + iy2) // 2
                item_bgr = self.COLOR_BGR.get(color, (200, 200, 200))
                cv2.circle(overlay, (item_swatch_cx, item_swatch_cy),
                           self.swatch_radius - 2, item_bgr, -1)
                cv2.circle(overlay, (item_swatch_cx, item_swatch_cy),
                           self.swatch_radius - 2, (255, 255, 255), 1)

                # Color name
                label_color = (255, 255, 255) if color == self.selected else (180, 180, 180)
                cv2.putText(overlay, color.capitalize(),
                            (item_swatch_cx + 20, item_swatch_cy + 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, label_color, 1)

                # Checkmark for selected
                if color == self.selected:
                    cv2.putText(overlay, ">>",
                                (ix2 - 40, item_swatch_cy + 5),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # Blend overlay for semi-transparency
        alpha = 0.85
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        return frame


# ────────────────────────────────────────────────────────────
# CAMERA TEST MODE
# ────────────────────────────────────────────────────────────

def test_camera(args: argparse.Namespace) -> None:
    """Test camera with ball detection visualization."""
    print("\n" + "=" * 60)
    print("  📷 CAMERA TEST — Ball Detection Visualization")
    print("=" * 60)

    from camera.camera_manager import CameraManager

    try:
        cam = CameraManager(camera_id=args.camera, width=1280, height=720)
    except RuntimeError as e:
        print(f"[ERROR] {e}")
        return

    detector = BallDetector(active_color=args.color)
    tracker = BallTracker()
    impact = ImpactDetector()

    colors = ["red", "green", "blue", "yellow"]
    color_idx = colors.index(args.color) if args.color in colors else 0

    # Create dropdown UI
    dropdown = ColorDropdown(colors=colors, initial_color=args.color)

    print(f"[INFO] Detecting {args.color} ball")
    print("[CONTROLS] q=quit | c=change color | d=toggle debug mask | click dropdown to pick color\n")

    show_mask = False

    # Mouse callback for dropdown interaction
    click_pos = [None]

    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            click_pos[0] = (x, y)

    cv2.namedWindow("Camera Test - Ball Detection")
    cv2.setMouseCallback("Camera Test - Ball Detection", mouse_callback)

    while True:
        frame = cam.read_frame()
        if frame is None:
            continue

        frame_w = frame.shape[1]

        # Handle dropdown click
        if click_pos[0] is not None:
            mx, my = click_pos[0]
            new_color = dropdown.handle_click(mx, my, frame_w)
            if new_color:
                detector.set_color(new_color)
                tracker.reset()
                color_idx = colors.index(new_color)
                print(f"[INFO] Switched to {new_color}")
            click_pos[0] = None

        # Detect
        result, mask, hsv = detector.detect_with_debug(frame)

        if result:
            centroid, radius, contour = result
            pos = tracker.update(centroid)
            velocity = tracker.get_velocity()

            # Draw detection
            frame = detector.draw_detection(frame, centroid, radius)
            frame = tracker.draw_trajectory(frame)

            # Impact detection
            if impact.check(velocity, pos):
                impact_pos = impact.get_impact_position()
                print(f"  💥 IMPACT at {impact_pos}")
                cv2.circle(frame, impact_pos, 20, (0, 0, 255), 3)

            # Show info
            cv2.putText(frame, f"Vel: {velocity:.0f} px/s", (10, 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"State: {impact.get_state().value}", (10, 165),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 0), 2)
        else:
            tracker.update(None)

        # HUD
        cv2.putText(frame, f"FPS: {cam.get_fps():.1f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"Tracking: {'YES' if tracker.is_tracking() else 'NO'}", (10, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 255, 0) if tracker.is_tracking() else (0, 0, 255), 2)

        # Draw the dropdown (replaces the old static "Color:" text)
        frame = dropdown.draw(frame)

        cv2.imshow("Camera Test - Ball Detection", frame)

        if show_mask:
            cv2.imshow("Detection Mask", mask)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            # Keyboard shortcut still works
            color_idx = (color_idx + 1) % len(colors)
            detector.set_color(colors[color_idx])
            dropdown.selected = colors[color_idx]
            tracker.reset()
            print(f"[INFO] Switched to {colors[color_idx]}")
        elif key == ord('d'):
            show_mask = not show_mask
            if not show_mask:
                cv2.destroyWindow("Detection Mask")

    cam.release()
    cv2.destroyAllWindows()


# ────────────────────────────────────────────────────────────
# CALIBRATION MODE
# ────────────────────────────────────────────────────────────

def run_calibration(args: argparse.Namespace) -> None:
    """Run the calibration wizard."""
    print("\n" + "=" * 60)
    print("  📐 CALIBRATION MODE")
    print("=" * 60)

    from camera.camera_manager import CameraManager

    try:
        cam = CameraManager(camera_id=args.camera, width=1280, height=720)
    except RuntimeError as e:
        print(f"[ERROR] {e}")
        return

    calibrator = CalibrationManager()

    # Capture a frame
    print("[INFO] Capturing reference frame...")
    time.sleep(1)  # Let camera stabilize
    frame = cam.read_frame()

    if frame is None:
        print("[ERROR] Could not capture frame!")
        cam.release()
        return

    success = calibrator.run_wizard(frame)

    if success:
        # Show calibration overlay
        print("\n[INFO] Showing calibration overlay. Press 'q' to exit.")
        while True:
            frame = cam.read_frame()
            if frame is not None:
                frame = calibrator.draw_calibration_overlay(frame)
                cv2.imshow("Calibration Verification", frame)
            if cv2.waitKey(30) & 0xFF == ord('q'):
                break

    cam.release()
    cv2.destroyAllWindows()


# ────────────────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────────────────

def run_pygame_game(args: argparse.Namespace) -> None:
    """Launch the Pygame-based game window."""
    from ui.game_window import PygameGameWindow
    game = PygameGameWindow(
        category=getattr(args, 'category', 'all'),
        difficulty=getattr(args, 'difficulty', 'medium'),
        num_questions=getattr(args, 'questions', 10),
        audio_enabled=not getattr(args, 'no_audio', False),
    )
    game.run()


def main() -> None:
    """Main entry point."""
    args = parse_args()

    print("=" * 60)
    print("  Interactive Vision-Based Educational Game System")
    print("  OpenCV Ball-Throwing Game for Early Education")
    print("=" * 60)

    if args.test_camera:
        test_camera(args)
    elif args.simulate:
        run_simulation(args)
    elif args.calibrate:
        run_calibration(args)
    elif args.pygame:
        run_pygame_game(args)
    else:
        # Default: launch Pygame game window
        print("\n[INFO] Starting Pygame game mode (use --simulate for legacy OpenCV mode)")
        run_pygame_game(args)


if __name__ == "__main__":
    main()
