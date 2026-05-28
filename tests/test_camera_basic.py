"""
Camera Test Script — Day 4 Verification
=========================================
Tests webcam capture and displays live feed with FPS counter.

Usage:
    python tests/test_camera_basic.py
    python tests/test_camera_basic.py --camera 1     # Use camera index 1
    python tests/test_camera_basic.py --width 1920 --height 1080  # 1080p

Controls:
    q  — Quit
    s  — Save a snapshot to assets/images/
    f  — Toggle FPS display
"""

import argparse
import time
import sys
import os

import pytest

# Skip if pytest collects this — it's an interactive script, not a unit test
pytestmark = pytest.mark.skip(reason="Interactive camera script, not a unit test. Run directly: python tests/test_camera_basic.py")


def camera_basic_test(camera_id: int = 0, width: int = 1280, height: int = 720) -> None:
    """Test basic camera capture with FPS display."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        print("[ERROR] OpenCV not installed. Run: pip install opencv-python numpy")
        print("[INFO]  Activate venv first: .\\venv\\Scripts\\activate")
        return

    print(f"[INFO] Opening camera {camera_id} at {width}x{height}...")

    # Try to open camera with retry logic
    cap = None
    for attempt in range(3):
        cap = cv2.VideoCapture(camera_id)
        if cap.isOpened():
            break
        print(f"[WARN] Attempt {attempt + 1}/3 failed. Retrying in 2s...")
        time.sleep(2)

    if not cap or not cap.isOpened():
        print(f"[ERROR] Could not open camera {camera_id}")
        print("[TIP]   Try different camera indices: 0, 1, 2")
        print("[TIP]   Check if camera is connected and not in use by another app")
        return

    # Set resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

    # Get actual resolution (camera may not support requested)
    actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"[INFO] Camera opened successfully!")
    print(f"[INFO] Resolution: {actual_w}x{actual_h}")
    print(f"[INFO] Backend: {cap.getBackendName()}")
    print()
    print("[CONTROLS]")
    print("  q — Quit")
    print("  s — Save snapshot")
    print("  f — Toggle FPS display")
    print()

    # FPS tracking
    show_fps = True
    frame_count = 0
    fps_start_time = time.time()
    fps_display = 0.0
    snapshot_count = 0

    # Stability tracking
    start_time = time.time()

    try:
        while True:
            ret, frame = cap.read()

            if not ret:
                print("[ERROR] Failed to read frame. Camera may have disconnected.")
                break

            frame_count += 1

            # Calculate FPS every 30 frames
            if frame_count % 30 == 0:
                elapsed = time.time() - fps_start_time
                fps_display = 30.0 / elapsed if elapsed > 0 else 0
                fps_start_time = time.time()

            # Draw FPS on frame
            if show_fps:
                cv2.putText(
                    frame,
                    f"FPS: {fps_display:.1f}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (0, 255, 0),
                    2
                )
                # Draw resolution
                cv2.putText(
                    frame,
                    f"Res: {actual_w}x{actual_h}",
                    (10, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )
                # Draw uptime
                uptime = time.time() - start_time
                minutes = int(uptime // 60)
                seconds = int(uptime % 60)
                cv2.putText(
                    frame,
                    f"Uptime: {minutes:02d}:{seconds:02d}",
                    (10, 95),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            # Display the frame
            cv2.imshow("Camera Test - Press 'q' to quit", frame)

            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                snapshot_path = os.path.join('assets', 'images', f'snapshot_{snapshot_count:03d}.png')
                os.makedirs(os.path.dirname(snapshot_path), exist_ok=True)
                cv2.imwrite(snapshot_path, frame)
                snapshot_count += 1
                print(f"[INFO] Snapshot saved: {snapshot_path}")
            elif key == ord('f'):
                show_fps = not show_fps

    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user")
    finally:
        total_time = time.time() - start_time
        cap.release()
        cv2.destroyAllWindows()

        # Print summary
        print()
        print("=" * 50)
        print("  Camera Test Summary")
        print("=" * 50)
        print(f"  Camera ID:    {camera_id}")
        print(f"  Resolution:   {actual_w}x{actual_h}")
        print(f"  Total Frames: {frame_count}")
        print(f"  Duration:     {total_time:.1f}s")
        print(f"  Average FPS:  {frame_count / total_time:.1f}" if total_time > 0 else "  Average FPS:  N/A")
        print(f"  Snapshots:    {snapshot_count}")
        print(f"  Status:       {'PASS [OK]' if frame_count > 0 else 'FAIL [FAIL]'}")
        print("=" * 50)


def main():
    parser = argparse.ArgumentParser(description="Camera Test Script")
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default: 0)")
    parser.add_argument("--width", type=int, default=1280, help="Width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Height (default: 720)")
    args = parser.parse_args()

    camera_basic_test(args.camera, args.width, args.height)


if __name__ == "__main__":
    main()
