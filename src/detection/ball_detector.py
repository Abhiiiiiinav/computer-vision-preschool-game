"""
BallDetector — Ball Detection Module
======================================
HSV color segmentation, noise filtering, contour detection, and centroid extraction.

Usage:
    from src.detection.ball_detector import BallDetector
    detector = BallDetector()
    result = detector.detect(frame)
    if result:
        centroid, radius, contour = result
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Dict, List


class BallDetector:
    """Detects a colored ball in a video frame using HSV segmentation.

    Args:
        color_ranges: Dict of HSV ranges. Key = color name, value = ((h_min,s_min,v_min), (h_max,s_max,v_max)).
        active_color: Which color to detect (key in color_ranges).
        blur_kernel: Gaussian blur kernel size (must be odd).
        morph_kernel_size: Morphological operation kernel size.
        morph_iterations: Number of erosion/dilation iterations.
        min_contour_area: Minimum contour area to consider.
        max_contour_area: Maximum contour area to consider.
    """

    def __init__(
        self,
        color_ranges: Optional[Dict[str, Tuple[Tuple, Tuple]]] = None,
        active_color: str = "red",
        blur_kernel: Tuple[int, int] = (11, 11),
        morph_kernel_size: Tuple[int, int] = (5, 5),
        morph_iterations: int = 2,
        min_contour_area: int = 500,
        max_contour_area: int = 50000
    ):
        # Default HSV ranges
        self.color_ranges = color_ranges or {
            "red_lower": ((0, 120, 70), (10, 255, 255)),
            "red_upper": ((170, 120, 70), (180, 255, 255)),
            "green": ((36, 50, 70), (89, 255, 255)),
            "blue": ((94, 80, 70), (126, 255, 255)),
            "yellow": ((20, 100, 100), (35, 255, 255)),
        }
        self.active_color = active_color
        self.blur_kernel = blur_kernel
        self.morph_kernel = np.ones(morph_kernel_size, np.uint8)
        self.morph_iterations = morph_iterations
        self.min_area = min_contour_area
        self.max_area = max_contour_area

    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        """Apply Gaussian blur and convert to HSV.

        Args:
            frame: BGR input frame.

        Returns:
            HSV color space frame.
        """
        blurred = cv2.GaussianBlur(frame, self.blur_kernel, 0)
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
        return hsv

    def create_mask(self, hsv: np.ndarray, color: Optional[str] = None) -> np.ndarray:
        """Create binary mask for the specified color.

        Args:
            hsv: HSV frame.
            color: Color name (default: self.active_color).

        Returns:
            Binary mask (white = detected color).
        """
        color = color or self.active_color

        if color == "red":
            # Red wraps around in HSV — combine two ranges
            lower1 = np.array(self.color_ranges["red_lower"][0])
            upper1 = np.array(self.color_ranges["red_lower"][1])
            lower2 = np.array(self.color_ranges["red_upper"][0])
            upper2 = np.array(self.color_ranges["red_upper"][1])
            mask1 = cv2.inRange(hsv, lower1, upper1)
            mask2 = cv2.inRange(hsv, lower2, upper2)
            mask = cv2.bitwise_or(mask1, mask2)
        elif color in self.color_ranges:
            lower = np.array(self.color_ranges[color][0])
            upper = np.array(self.color_ranges[color][1])
            mask = cv2.inRange(hsv, lower, upper)
        else:
            raise ValueError(f"Unknown color '{color}'. Available: {list(self.color_ranges.keys())}")

        # Morphological operations to clean mask
        mask = cv2.erode(mask, self.morph_kernel, iterations=self.morph_iterations)
        mask = cv2.dilate(mask, self.morph_kernel, iterations=self.morph_iterations)

        return mask

    def find_ball(self, mask: np.ndarray) -> Optional[Tuple[Tuple[int, int], float, np.ndarray]]:
        """Find the largest ball-like contour in the mask.

        Args:
            mask: Binary mask from create_mask().

        Returns:
            Tuple of (centroid, radius, contour) or None if not found.
        """
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            return None

        # Filter by area and find largest
        valid_contours = [
            c for c in contours
            if self.min_area < cv2.contourArea(c) < self.max_area
        ]

        if not valid_contours:
            return None

        # Get largest contour
        largest = max(valid_contours, key=cv2.contourArea)

        # Get centroid using moments
        M = cv2.moments(largest)
        if M["m00"] == 0:
            return None

        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])

        # Get minimum enclosing circle
        (_, _), radius = cv2.minEnclosingCircle(largest)

        return ((cx, cy), float(radius), largest)

    def detect(self, frame: np.ndarray) -> Optional[Tuple[Tuple[int, int], float, np.ndarray]]:
        """Full detection pipeline: preprocess → mask → find ball.

        Args:
            frame: BGR input frame from camera.

        Returns:
            Tuple of (centroid, radius, contour) or None.
        """
        hsv = self.preprocess(frame)
        mask = self.create_mask(hsv)
        return self.find_ball(mask)

    def detect_with_debug(self, frame: np.ndarray) -> Tuple[
        Optional[Tuple[Tuple[int, int], float, np.ndarray]],
        np.ndarray,
        np.ndarray
    ]:
        """Detection with debug outputs (mask and HSV frame).

        Returns:
            Tuple of (detection_result, mask, hsv_frame).
        """
        hsv = self.preprocess(frame)
        mask = self.create_mask(hsv)
        result = self.find_ball(mask)
        return result, mask, hsv

    def draw_detection(self, frame: np.ndarray,
                       centroid: Tuple[int, int],
                       radius: float) -> np.ndarray:
        """Draw detection visualization on frame.

        Args:
            frame: Input frame to draw on.
            centroid: Ball center (x, y).
            radius: Ball radius.

        Returns:
            Frame with visualization drawn.
        """
        output = frame.copy()

        # Draw enclosing circle
        cv2.circle(output, centroid, int(radius), (0, 255, 255), 2)

        # Draw centroid
        cv2.circle(output, centroid, 5, (0, 0, 255), -1)

        # Label
        cv2.putText(
            output,
            f"Ball ({centroid[0]}, {centroid[1]})",
            (centroid[0] - 50, centroid[1] - int(radius) - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        return output

    def set_color(self, color: str) -> None:
        """Change the active detection color."""
        self.active_color = color

    def update_range(self, color_key: str, lower: Tuple, upper: Tuple) -> None:
        """Update HSV range for a color."""
        self.color_ranges[color_key] = (lower, upper)
