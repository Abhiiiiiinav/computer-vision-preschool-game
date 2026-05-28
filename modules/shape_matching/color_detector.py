"""
Color Detector -- Camera-Based Color Recognition
====================================================
Detects the dominant color of objects held up to the camera
using HSV color-space analysis.

Supported colors:
  Red, Orange, Yellow, Green, Blue, Purple, Pink, Brown, Black, White, Gray

Pipeline:
  1. Extract center region of frame (ROI)
  2. Convert to HSV color space
  3. Mask each color range and compute pixel coverage
  4. Pick the color with highest coverage
  5. Temporal smoothing via history voting (10-frame window)
"""

import math
from typing import Optional, Tuple, List, Dict
from collections import Counter

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


# ===================================================================
# COLOR DEFINITIONS
# ===================================================================

# Each color has: name, display RGB, HSV lower bound, HSV upper bound
# HSV ranges: H=[0,179], S=[0,255], V=[0,255]

COLORS = [
    {
        "name": "Red",
        "rgb": (220, 60, 60),
        "hsv_ranges": [
            ((0, 100, 70), (8, 255, 255)),        # Low-hue red
            ((170, 100, 70), (179, 255, 255)),     # High-hue red (wraps around)
        ],
    },
    {
        "name": "Orange",
        "rgb": (255, 165, 50),
        "hsv_ranges": [
            ((9, 100, 100), (20, 255, 255)),
        ],
    },
    {
        "name": "Yellow",
        "rgb": (255, 220, 50),
        "hsv_ranges": [
            ((21, 80, 100), (34, 255, 255)),
        ],
    },
    {
        "name": "Green",
        "rgb": (60, 180, 75),
        "hsv_ranges": [
            ((35, 60, 50), (85, 255, 255)),
        ],
    },
    {
        "name": "Blue",
        "rgb": (70, 130, 230),
        "hsv_ranges": [
            ((90, 80, 50), (130, 255, 255)),
        ],
    },
    {
        "name": "Purple",
        "rgb": (150, 80, 200),
        "hsv_ranges": [
            ((131, 70, 50), (150, 255, 255)),
        ],
    },
    {
        "name": "Pink",
        "rgb": (255, 140, 180),
        "hsv_ranges": [
            ((151, 40, 100), (169, 255, 255)),
        ],
    },
    {
        "name": "Brown",
        "rgb": (150, 100, 50),
        "hsv_ranges": [
            ((8, 80, 30), (20, 255, 170)),
        ],
    },
    {
        "name": "Black",
        "rgb": (40, 40, 40),
        "hsv_ranges": [
            ((0, 0, 0), (179, 255, 40)),
        ],
    },
    {
        "name": "White",
        "rgb": (240, 240, 240),
        "hsv_ranges": [
            ((0, 0, 200), (179, 30, 255)),
        ],
    },
    {
        "name": "Gray",
        "rgb": (128, 128, 128),
        "hsv_ranges": [
            ((0, 0, 40), (179, 40, 199)),
        ],
    },
]

COLOR_NAMES = [c["name"] for c in COLORS]


def get_color_info(name: str) -> Optional[Dict]:
    """Get color metadata by name."""
    for c in COLORS:
        if c["name"].lower() == name.lower():
            return c
    return None


# ===================================================================
# COLOR DETECTOR CLASS
# ===================================================================

class ColorDetector:
    """Detects dominant colors from camera frames using HSV analysis.

    Uses center-region ROI analysis with multi-range HSV masking
    and temporal smoothing for stable color detection.
    """

    def __init__(self, roi_fraction: float = 0.4):
        """
        Args:
            roi_fraction: Fraction of frame center to analyze (0.0 to 1.0).
                         0.4 means the center 40% of the frame.
        """
        self.roi_fraction = roi_fraction
        self._history: List[str] = []
        self._history_size = 18  # Increased from 10 to 18 (0.6 seconds at 30 FPS)
        # Increased clipLimit from 3.0 to 4.0 for better contrast in varied lighting
        # Reduced tileGridSize from (8,8) to (6,6) for finer local adaptation
        self._clahe = cv2.createCLAHE(
            clipLimit=4.0, tileGridSize=(6, 6)
        ) if CV2_AVAILABLE else None
        
        # Hysteresis mechanism for stable detection
        self._current_stable_color: Optional[str] = None
        self._candidate_color: Optional[str] = None
        self._candidate_count: int = 0
        self._hysteresis_threshold = 6  # Require 6 consecutive frames to switch
        
        # Confidence smoothing via exponential moving average
        self._confidence_ema: Optional[float] = None
        self._ema_alpha = 0.3

    def detect_color(self, frame) -> Tuple[Optional[str], float, Dict[str, float]]:
        """Detect the dominant color in the center of the frame.

        Args:
            frame: BGR camera frame (numpy array)

        Returns:
            (color_name, confidence, all_scores) or (None, 0.0, {})
        """
        if not CV2_AVAILABLE or frame is None:
            return None, 0.0, {}

        h, w = frame.shape[:2]

        # Extract center ROI
        margin_x = int(w * (1 - self.roi_fraction) / 2)
        margin_y = int(h * (1 - self.roi_fraction) / 2)
        roi = frame[margin_y:h - margin_y, margin_x:w - margin_x]

        # Preprocessing: blur BEFORE normalization for better noise reduction
        roi = cv2.GaussianBlur(roi, (5, 5), 0)

        # Illumination normalization via CLAHE on LAB lightness channel
        if self._clahe is not None:
            lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB)
            l_ch, a_ch, b_ch = cv2.split(lab)
            l_ch = self._clahe.apply(l_ch)
            roi = cv2.cvtColor(cv2.merge([l_ch, a_ch, b_ch]), cv2.COLOR_LAB2BGR)

        # Convert to HSV
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        total_pixels = hsv.shape[0] * hsv.shape[1]

        if total_pixels == 0:
            return None, 0.0, {}

        # Score each color by pixel coverage in the ROI
        scores: Dict[str, float] = {}
        morph_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        for color_def in COLORS:
            mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
            for (lower, upper) in color_def["hsv_ranges"]:
                partial = cv2.inRange(hsv, np.array(lower), np.array(upper))
                mask = cv2.bitwise_or(mask, partial)

            # Morphological cleaning: remove noise, fill small holes
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, morph_kernel, iterations=1)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, morph_kernel, iterations=1)

            coverage = float(cv2.countNonZero(mask)) / total_pixels
            scores[color_def["name"]] = round(coverage, 4)

        # Pick the best color
        if not scores:
            return None, 0.0, {}

        best_color = max(scores, key=scores.get)
        best_coverage = scores[best_color]
        
        # Temporal consistency weighting: add small bonus to current stable color
        if self._current_stable_color and self._current_stable_color in scores:
            scores[self._current_stable_color] = min(1.0, scores[self._current_stable_color] + 0.05)
            # Re-evaluate best color after bonus
            best_color = max(scores, key=scores.get)
            best_coverage = scores[best_color]

        # Disambiguation for confusable color pairs
        confusable_pairs = [
            ("Orange", "Brown"),
            ("Red", "Pink"),
            ("Blue", "Purple"),
        ]

        sorted_colors = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        if len(sorted_colors) >= 2:
            top_color, top_cov = sorted_colors[0]
            runner_color, runner_cov = sorted_colors[1]
            # If top two are within 3% and form a confusable pair, use HSV centroid
            if top_cov - runner_cov < 0.03:
                for c1, c2 in confusable_pairs:
                    if {top_color, runner_color} == {c1, c2}:
                        # Use mean saturation+value in ROI to disambiguate
                        mean_s = float(np.mean(hsv[:, :, 1]))
                        mean_v = float(np.mean(hsv[:, :, 2]))
                        if {c1, c2} == {"Orange", "Brown"}:
                            best_color = "Orange" if mean_v > 145 else "Brown"
                        elif {c1, c2} == {"Red", "Pink"}:
                            best_color = "Red" if mean_s > 100 else "Pink"
                        elif {c1, c2} == {"Blue", "Purple"}:
                            best_color = "Blue" if mean_s > 120 else "Purple"
                        top_cov = max(top_cov, runner_cov)  # use higher coverage
                        break

        best_coverage = scores.get(best_color, best_coverage)

        # Minimum coverage threshold (at least 8% of ROI)
        if best_coverage < 0.08:
            return None, 0.0, scores

        # Map coverage to confidence (0.08 -> 0.5, 0.50+ -> 1.0)
        confidence = min(1.0, 0.5 + (best_coverage - 0.08) * (0.5 / 0.42))
        
        # Apply confidence smoothing via exponential moving average
        if self._confidence_ema is None:
            self._confidence_ema = confidence
        else:
            self._confidence_ema = self._ema_alpha * confidence + (1 - self._ema_alpha) * self._confidence_ema
        smoothed_confidence = self._confidence_ema

        # Hysteresis mechanism: require sustained evidence before switching
        if best_color == self._current_stable_color:
            # Same as current - reset candidate
            self._candidate_color = None
            self._candidate_count = 0
        elif best_color == self._candidate_color:
            # Accumulate evidence for candidate
            self._candidate_count += 1
            if self._candidate_count >= self._hysteresis_threshold:
                # Enough evidence - switch to new color
                self._current_stable_color = self._candidate_color
                self._candidate_color = None
                self._candidate_count = 0
            else:
                # Not enough evidence yet - keep current stable color
                best_color = self._current_stable_color if self._current_stable_color else best_color
        else:
            # New candidate detected
            self._candidate_color = best_color
            self._candidate_count = 1
            # Keep current stable color until candidate accumulates evidence
            best_color = self._current_stable_color if self._current_stable_color else best_color

        # Temporal smoothing with history
        self._history.append(best_color)
        if len(self._history) > self._history_size:
            self._history.pop(0)

        smoothed = self._majority_vote()
        if smoothed:
            best_color = smoothed
            # Update stable color if majority vote confirms it
            if self._current_stable_color is None:
                self._current_stable_color = best_color

        return best_color, round(smoothed_confidence, 3), scores

    def _majority_vote(self) -> Optional[str]:
        """Return most common color in recent history."""
        if not self._history:
            return None
        counts = Counter(self._history)
        most_common, count = counts.most_common(1)[0]
        # Increased threshold from 50% to 65%
        if count >= max(3, len(self._history) * 0.65):
            return most_common
        return self._history[-1]

    def draw_detection(self, frame, color_name: str, confidence: float,
                       scores: Dict[str, float]):
        """Draw color detection overlay on the frame.

        Shows the ROI rectangle and detected color label.
        """
        if not CV2_AVAILABLE or frame is None:
            return

        h, w = frame.shape[:2]
        margin_x = int(w * (1 - self.roi_fraction) / 2)
        margin_y = int(h * (1 - self.roi_fraction) / 2)

        # Draw ROI rectangle
        color_info = get_color_info(color_name) if color_name else None
        border_rgb = color_info["rgb"] if color_info else (255, 255, 255)
        border_bgr = (border_rgb[2], border_rgb[1], border_rgb[0])

        cv2.rectangle(frame,
                      (margin_x, margin_y),
                      (w - margin_x, h - margin_y),
                      border_bgr, 3)

        # Label
        if color_name:
            label = f"{color_name} ({confidence * 100:.0f}%)"
            cv2.putText(frame, label, (margin_x, margin_y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, border_bgr, 2)

        # Color swatch in bottom-right
        if color_info:
            swatch_size = 40
            sx = w - margin_x - swatch_size - 5
            sy = h - margin_y - swatch_size - 5
            cv2.rectangle(frame, (sx, sy), (sx + swatch_size, sy + swatch_size),
                          border_bgr, -1)
            cv2.rectangle(frame, (sx, sy), (sx + swatch_size, sy + swatch_size),
                          (255, 255, 255), 2)

    def reset_history(self):
        """Clear detection history (call when starting a new round)."""
        self._history.clear()
