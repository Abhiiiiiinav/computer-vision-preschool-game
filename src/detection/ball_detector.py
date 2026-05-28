"""
DetectionModule — Ball Detection Module
========================================
HSV color segmentation for ball detection following the Enhanced Ball Tracking System design.

This module implements the Detection Module as specified in the design document:
- BGR to HSV conversion
- HSV color range thresholding
- Morphological operations (erosion, dilation)
- Contour detection
- Centroid calculation
- Runtime HSV range updates

Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8
Performance target: <15ms per frame
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Dict, List

from config.config import HSV_RANGES, COLOR_BGR


class BallDetector:
    """Detects colored balls in video frames using HSV thresholding."""

    def __init__(
        self,
        active_color: str = "red",
        min_contour_area: int = 500,
        blur_kernel: Tuple[int, int] = (11, 11)
    ):
        """Initialize detector with default color ranges."""
        self.color_ranges = {}
        
        # Build color ranges from config
        for key, val in HSV_RANGES.items():
            self.color_ranges[key] = [val]
            
        # Treat red specially by combining red_lower and red_upper
        if "red_lower" in HSV_RANGES and "red_upper" in HSV_RANGES:
            self.color_ranges["red"] = [
                HSV_RANGES["red_lower"], 
                HSV_RANGES["red_upper"]
            ]
        
        if active_color not in self.color_ranges:
            raise ValueError(f"Unknown color '{active_color}'")
            
        self.active_color = active_color
        self.min_contour_area = min_contour_area
        self.blur_kernel = blur_kernel
        self.morph_kernel = np.ones((5, 5), np.uint8)

    def set_color(self, color: str) -> None:
        """Change the active tracking color."""
        if color not in self.color_ranges:
            raise ValueError(f"Unknown color: {color}")
        self.active_color = color

    def update_range(
        self,
        color: str,
        lower: Tuple[int, int, int],
        upper: Tuple[int, int, int]
    ) -> None:
        """Update HSV range for a specific color."""
        self.color_ranges[color] = [(lower, upper)]

    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        """Apply blur and convert to HSV."""
        blurred = cv2.GaussianBlur(frame, self.blur_kernel, 0)
        return cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    def create_mask(self, hsv: np.ndarray, color: Optional[str] = None) -> np.ndarray:
        """Create binary mask for the specified color."""
        color_key = color or self.active_color
        if color_key not in self.color_ranges:
            raise ValueError(f"Unknown color: {color_key}")

        ranges = self.color_ranges[color_key]
        
        # Handle multiple ranges (e.g., for red wrapping around hue 180)
        mask = None
        for lower, upper in ranges:
            lower_np = np.array(lower, dtype=np.uint8)
            upper_np = np.array(upper, dtype=np.uint8)
            current_mask = cv2.inRange(hsv, lower_np, upper_np)
            
            if mask is None:
                mask = current_mask
            else:
                mask = cv2.bitwise_or(mask, current_mask)

        # Morphological operations to remove noise
        mask = cv2.erode(mask, self.morph_kernel, iterations=2)
        mask = cv2.dilate(mask, self.morph_kernel, iterations=2)
        
        return mask

    def _find_ball(self, mask: np.ndarray) -> Optional[Tuple[Tuple[int, int], float, np.ndarray]]:
        """Find the largest contour and its centroid/radius."""
        contours, _ = cv2.findContours(
            mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        if not contours:
            return None

        # Find largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        if cv2.contourArea(largest_contour) < self.min_contour_area:
            return None

        # Get enclosing circle
        ((x, y), radius) = cv2.minEnclosingCircle(largest_contour)
        
        # Get centroid using moments for better accuracy
        M = cv2.moments(largest_contour)
        if M["m00"] > 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
        else:
            cx, cy = int(x), int(y)

        return ((cx, cy), float(radius), largest_contour)

    def detect(self, frame: np.ndarray) -> Optional[Tuple[Tuple[int, int], float, np.ndarray]]:
        """Full detection pipeline."""
        hsv = self.preprocess(frame)
        mask = self.create_mask(hsv)
        return self._find_ball(mask)

    def detect_with_debug(self, frame: np.ndarray) -> Tuple[Optional[Tuple[Tuple[int, int], float, np.ndarray]], np.ndarray, np.ndarray]:
        """Detection pipeline returning intermediate images."""
        hsv = self.preprocess(frame)
        mask = self.create_mask(hsv)
        result = self._find_ball(mask)
        return result, mask, hsv

    def draw_detection(
        self,
        frame: np.ndarray,
        centroid: Tuple[int, int],
        radius: float
    ) -> np.ndarray:
        """Draw the detected ball with its specific color."""
        result = frame.copy()
        
        # Use color from config
        bgr_color = COLOR_BGR.get(self.active_color, (0, 255, 255))
        
        # Draw outer circle and centroid
        cv2.circle(result, centroid, int(radius), bgr_color, 2)
        cv2.circle(result, centroid, 5, bgr_color, -1)
        
        # Draw coordinates
        cv2.putText(
            result,
            f"{centroid[0]}, {centroid[1]}",
            (centroid[0] - 20, centroid[1] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            bgr_color,
            2
        )
        
        return result
