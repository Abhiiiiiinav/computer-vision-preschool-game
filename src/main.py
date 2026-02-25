"""
Main Entry Point — Interactive Vision-Based Educational Game System
====================================================================
Runs the full pipeline: Camera → Detection → Grid → Game → Feedback

Usage:
    python src/main.py                          # Full game (requires camera)
    python src/main.py --test-camera            # Test camera only
    python src/main.py --simulate               # Simulate with mouse clicks (no camera)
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
from game.question_engine import QuestionEngine
from game.score_manager import ScoreManager


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Interactive Vision-Based Educational Game System"
    )
    parser.add_argument("--test-camera", action="store_true",
                        help="Test camera capture only")
    parser.add_argument("--simulate", action="store_true",
                        help="Simulate game with mouse clicks (no camera needed)")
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
    print("  🎮 SIMULATION MODE — Click on grid cells to answer")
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
    feedback_until = 0
    feedback_color = None
    feedback_cell = None
    correct_cell = None
    current_mapping = {}
    question_start_time = time.monotonic()

    # Load first question
    current_q = questions.get_next_question()
    if current_q:
        current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)

    game_state = "PLAYING"  # PLAYING, FEEDBACK, ENDED

    print("\n[CONTROLS] Click on a cell to answer | Press 'q' to quit | Press 'r' to restart\n")

    while True:
        # Create canvas
        canvas = np.zeros((WINDOW_H, WINDOW_W, 3), dtype=np.uint8)
        canvas[:] = (40, 40, 40)  # Dark background

        if game_state == "ENDED":
            # Show final results
            stats = scorer.get_stats()
            cv2.putText(canvas, "GAME OVER!", (WINDOW_W // 2 - 150, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
            cv2.putText(canvas, f"Score: {stats['score']}", (WINDOW_W // 2 - 100, 160),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
            cv2.putText(canvas, f"Correct: {stats['correct']}/{stats['total']}", (WINDOW_W // 2 - 130, 220),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.putText(canvas, f"Accuracy: {stats['accuracy']}%", (WINDOW_W // 2 - 120, 270),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.putText(canvas, f"Best Streak: {stats['max_streak']}", (WINDOW_W // 2 - 120, 320),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.putText(canvas, "Press 'r' to restart or 'q' to quit",
                        (WINDOW_W // 2 - 220, 400),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 150, 150), 2)

        else:
            # Draw header
            progress = questions.get_progress()
            score = scorer.get_score()
            streak = scorer.get_streak()

            cv2.putText(canvas, f"Q{progress['current']}/{max_questions}",
                        (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)
            cv2.putText(canvas, f"Score: {score}",
                        (WINDOW_W // 2 - 50, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            if streak > 1:
                cv2.putText(canvas, f"Streak: {streak}!",
                            (WINDOW_W - 180, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

            # Draw question
            if current_q:
                q_text = current_q.get("question_text", "?")
                # Split long questions
                if len(q_text) > 40:
                    mid = len(q_text) // 2
                    space = q_text.rfind(' ', 0, mid)
                    if space > 0:
                        cv2.putText(canvas, q_text[:space], (30, 85),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                        cv2.putText(canvas, q_text[space+1:], (30, 120),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                    else:
                        cv2.putText(canvas, q_text, (30, 100),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
                else:
                    cv2.putText(canvas, q_text, (30, 100),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

            # Draw feedback highlight
            if game_state == "FEEDBACK" and feedback_cell is not None:
                canvas = grid.highlight_cell(canvas, feedback_cell[0], feedback_cell[1],
                                             color=feedback_color, alpha=0.4)
                if correct_cell and correct_cell != feedback_cell:
                    canvas = grid.highlight_cell(canvas, correct_cell[0], correct_cell[1],
                                                 color=(0, 255, 0), alpha=0.3)

            # Draw grid
            canvas = grid.draw_grid(canvas, color=(200, 200, 200), thickness=2, show_labels=False)

            # Draw options in cells
            if current_q and current_mapping:
                options = current_q.get("options", [])
                for cell_id, opt_idx in current_mapping.items():
                    if opt_idx < len(options):
                        row = cell_id // grid.cols
                        col = cell_id % grid.cols
                        cx, cy = grid.get_cell_center(row, col)
                        option_text = options[opt_idx].get("text", "?")

                        # Draw colored circle for color questions
                        if "color" in options[opt_idx]:
                            bgr = tuple(options[opt_idx]["color"])
                            cv2.circle(canvas, (cx, cy - 15), 25, bgr, -1)
                            cv2.circle(canvas, (cx, cy - 15), 25, (255, 255, 255), 2)

                        cv2.putText(canvas, option_text,
                                    (cx - len(option_text) * 7, cy + 25),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            # Difficulty badge
            diff_colors = {"easy": (0, 200, 0), "medium": (0, 200, 255), "hard": (0, 0, 200)}
            cv2.putText(canvas, args.difficulty.upper(),
                        (WINDOW_W - 120, WINDOW_H - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, diff_colors[args.difficulty], 2)

        # Handle feedback timeout
        if game_state == "FEEDBACK" and time.monotonic() > feedback_until:
            questions_answered += 1
            if questions_answered >= max_questions or not questions.has_more():
                game_state = "ENDED"
                stats = scorer.get_stats()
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
                        pts = scorer.add_correct(answer_time=answer_time, question_id=q_id)
                        feedback_color = (0, 255, 0)  # Green
                        print(f"  ✅ CORRECT! +{pts} points (streak: {scorer.get_streak()})")
                    else:
                        scorer.add_incorrect(answer_time=answer_time, question_id=q_id)
                        feedback_color = (0, 0, 255)  # Red
                        correct_opt = questions.get_correct_option()
                        print(f"  ❌ Wrong! Correct answer was option {correct_opt}")

                    feedback_cell = cell
                    # Find correct cell for highlighting
                    correct_cell = None
                    for cid, oidx in current_mapping.items():
                        if oidx == questions.get_correct_option():
                            correct_cell = (cid // grid.cols, cid % grid.cols)
                            break

                    feedback_until = time.monotonic() + 2.0
                    game_state = "FEEDBACK"

            click_pos[0] = None

        # Display
        cv2.imshow("Educational Game - Simulation", canvas)

        key = cv2.waitKey(30) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            # Restart
            questions.reset()
            scorer.reset()
            questions_answered = 0
            current_q = questions.get_next_question()
            current_mapping = questions.map_options_to_cells(grid.rows, grid.cols)
            question_start_time = time.monotonic()
            game_state = "PLAYING"
            print("\n[INFO] Game restarted!\n")

    cv2.destroyAllWindows()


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

    print(f"[INFO] Detecting {args.color} ball")
    print("[CONTROLS] q=quit | c=change color | d=toggle debug mask\n")

    show_mask = False
    colors = ["red", "green", "blue", "yellow"]
    color_idx = colors.index(args.color) if args.color in colors else 0

    while True:
        frame = cam.read_frame()
        if frame is None:
            continue

        # Detect
        result, mask, hsv = detector.detect_with_debug(frame)

        if result:
            centroid, radius, contour = result
            pos = tracker.update(centroid)
            velocity = tracker.get_velocity()

            # Draw detection
            frame = detector.draw_detection(frame, centroid, radius)
            frame = tracker.draw_trajectory(frame)

            # Show info
            cv2.putText(frame, f"Vel: {velocity:.0f} px/s", (10, 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            tracker.update(None)

        # HUD
        cv2.putText(frame, f"FPS: {cam.get_fps():.1f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.putText(frame, f"Color: {detector.active_color}", (10, 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Tracking: {'YES' if tracker.is_tracking() else 'NO'}", (10, 95),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (0, 255, 0) if tracker.is_tracking() else (0, 0, 255), 2)

        cv2.imshow("Camera Test - Ball Detection", frame)

        if show_mask:
            cv2.imshow("Detection Mask", mask)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            color_idx = (color_idx + 1) % len(colors)
            detector.set_color(colors[color_idx])
            tracker.reset()
            print(f"[INFO] Switched to {colors[color_idx]}")
        elif key == ord('d'):
            show_mask = not show_mask
            if not show_mask:
                cv2.destroyWindow("Detection Mask")

    cam.release()
    cv2.destroyAllWindows()


# ────────────────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────────────────

def main() -> None:
    """Main entry point."""
    args = parse_args()

    print("=" * 60)
    print("  🎯 Interactive Vision-Based Educational Game System")
    print("     OpenCV Ball-Throwing Game for Early Education")
    print("=" * 60)

    if args.test_camera:
        test_camera(args)
    elif args.simulate:
        run_simulation(args)
    elif args.calibrate:
        print("[INFO] Calibration wizard — coming in Phase 4")
    else:
        # Default: try simulation if no camera
        print("\n[INFO] Starting simulation mode (use --test-camera for camera mode)")
        run_simulation(args)


if __name__ == "__main__":
    main()
