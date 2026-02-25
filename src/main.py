"""
Main Entry Point — Interactive Vision-Based Educational Game System
====================================================================
Orchestrates all modules: Camera → Detection → Mapping → Game → Feedback

Usage:
    python src/main.py                  # Run the game
    python src/main.py --test-camera    # Test camera capture only
    python src/main.py --calibrate      # Run calibration wizard
"""

import argparse
import sys


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Interactive Vision-Based Educational Game System"
    )
    parser.add_argument(
        "--test-camera",
        action="store_true",
        help="Test camera capture and display live feed"
    )
    parser.add_argument(
        "--calibrate",
        action="store_true",
        help="Run the calibration wizard"
    )
    parser.add_argument(
        "--difficulty",
        choices=["easy", "medium", "hard"],
        default="medium",
        help="Set game difficulty (default: medium)"
    )
    parser.add_argument(
        "--category",
        choices=["colors", "animals", "fruits", "vegetables", "all"],
        default="all",
        help="Set question category (default: all)"
    )
    parser.add_argument(
        "--no-audio",
        action="store_true",
        help="Disable audio feedback"
    )
    return parser.parse_args()


def test_camera() -> None:
    """Quick camera capture test — displays live feed until 'q' is pressed."""
    # TODO: Implement in Phase 3, Day 15
    print("[INFO] Camera test mode — implementation coming in Phase 3 (Day 15)")
    print("[INFO] Will display live camera feed. Press 'q' to quit.")


def run_calibration() -> None:
    """Run the calibration wizard for camera-to-projection mapping."""
    # TODO: Implement in Phase 4, Day 29
    print("[INFO] Calibration wizard — implementation coming in Phase 4 (Day 29)")


def run_game(difficulty: str, category: str, audio: bool) -> None:
    """Run the main game loop."""
    # TODO: Implement in Phase 5, Day 43
    print("[INFO] Game engine — implementation coming in Phase 5 (Day 43)")
    print(f"[INFO] Settings: difficulty={difficulty}, category={category}, audio={audio}")


def main() -> None:
    """Main entry point."""
    args = parse_args()

    print("=" * 60)
    print("  Interactive Vision-Based Educational Game System")
    print("  OpenCV Ball-Throwing Game for Early Education")
    print("=" * 60)
    print()

    if args.test_camera:
        test_camera()
    elif args.calibrate:
        run_calibration()
    else:
        run_game(
            difficulty=args.difficulty,
            category=args.category,
            audio=not args.no_audio
        )


if __name__ == "__main__":
    main()
