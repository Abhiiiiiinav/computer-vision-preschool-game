"""
HSV Color Range Finder — Interactive Trackbar Tool
=====================================================
Opens a webcam feed with trackbars to tune HSV color thresholds in real-time.
Useful for finding the exact HSV range for your ball color.

Usage:
    python tools/hsv_color_finder.py
    python tools/hsv_color_finder.py --camera 1

Controls:
    q — Quit and print the selected HSV range
    s — Save current HSV values to config
    r — Reset trackbars to default
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def nothing(x):
    """Trackbar callback — required but unused."""
    pass


def run_hsv_finder(camera_id: int = 0) -> None:
    """Run interactive HSV color range finder."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        print("[ERROR] OpenCV not installed. Run: pip install opencv-python numpy")
        return

    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open camera {camera_id}")
        return

    # Create window with trackbars
    cv2.namedWindow("HSV Tuner")
    cv2.createTrackbar("H Min", "HSV Tuner", 0, 179, nothing)
    cv2.createTrackbar("H Max", "HSV Tuner", 179, 179, nothing)
    cv2.createTrackbar("S Min", "HSV Tuner", 50, 255, nothing)
    cv2.createTrackbar("S Max", "HSV Tuner", 255, 255, nothing)
    cv2.createTrackbar("V Min", "HSV Tuner", 50, 255, nothing)
    cv2.createTrackbar("V Max", "HSV Tuner", 255, 255, nothing)

    print("[INFO] HSV Color Range Finder")
    print("[INFO] Adjust trackbars to isolate your ball color")
    print("[INFO] Press 'q' to quit and print values")
    print()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Apply Gaussian blur
            blurred = cv2.GaussianBlur(frame, (11, 11), 0)

            # Convert to HSV
            hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

            # Get trackbar values
            h_min = cv2.getTrackbarPos("H Min", "HSV Tuner")
            h_max = cv2.getTrackbarPos("H Max", "HSV Tuner")
            s_min = cv2.getTrackbarPos("S Min", "HSV Tuner")
            s_max = cv2.getTrackbarPos("S Max", "HSV Tuner")
            v_min = cv2.getTrackbarPos("V Min", "HSV Tuner")
            v_max = cv2.getTrackbarPos("V Max", "HSV Tuner")

            # Create mask
            lower = np.array([h_min, s_min, v_min])
            upper = np.array([h_max, s_max, v_max])
            mask = cv2.inRange(hsv, lower, upper)

            # Apply morphological operations
            kernel = np.ones((5, 5), np.uint8)
            mask = cv2.erode(mask, kernel, iterations=2)
            mask = cv2.dilate(mask, kernel, iterations=2)

            # Bitwise AND to show only the selected color
            result = cv2.bitwise_and(frame, frame, mask=mask)

            # Display HSV values on frame
            cv2.putText(result, f"H: {h_min}-{h_max}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(result, f"S: {s_min}-{s_max}", (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(result, f"V: {v_min}-{v_max}", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            # Show windows
            cv2.imshow("HSV Tuner", result)
            cv2.imshow("Original", frame)
            cv2.imshow("Mask", mask)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                # Reset trackbars
                cv2.setTrackbarPos("H Min", "HSV Tuner", 0)
                cv2.setTrackbarPos("H Max", "HSV Tuner", 179)
                cv2.setTrackbarPos("S Min", "HSV Tuner", 50)
                cv2.setTrackbarPos("S Max", "HSV Tuner", 255)
                cv2.setTrackbarPos("V Min", "HSV Tuner", 50)
                cv2.setTrackbarPos("V Max", "HSV Tuner", 255)

    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()

        # Print final values
        print()
        print("=" * 50)
        print("  Selected HSV Range")
        print("=" * 50)
        print(f'  Lower: ({h_min}, {s_min}, {v_min})')
        print(f'  Upper: ({h_max}, {s_max}, {v_max})')
        print()
        print("  Add to config/config.py:")
        print(f'  "your_color": (({h_min}, {s_min}, {v_min}), ({h_max}, {s_max}, {v_max})),')
        print("=" * 50)


def main():
    parser = argparse.ArgumentParser(description="HSV Color Range Finder")
    parser.add_argument("--camera", type=int, default=0, help="Camera index")
    args = parser.parse_args()
    run_hsv_finder(args.camera)


if __name__ == "__main__":
    main()
