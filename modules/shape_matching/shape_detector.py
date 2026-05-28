"""
Shape Detector -- CV-Based Shape Classification (Optimized)
=============================================================
Uses multi-strategy OpenCV analysis to reliably identify physical
shapes held up to the camera.

Strategies used per shape:
  Circle    - circularity + solidity + vertex saturation
  Triangle  - vertex count + angle variance + convexity
  Square    - vertex count + aspect ratio + right-angle check
  Rectangle - vertex count + aspect ratio + right-angle check

Supported shapes: Circle, Triangle, Square, Rectangle
"""

import math
from typing import Optional, Tuple, List, Dict

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("[ShapeDetector] WARNING: opencv-python not installed.")


# ===================================================================
# SHAPE DEFINITIONS
# ===================================================================

SHAPES = [
    {"name": "Circle",    "icon": "[O]",  "sides": 0,  "color": (255, 100, 100)},
    {"name": "Triangle",  "icon": "[/\\]", "sides": 3,  "color": (100, 255, 100)},
    {"name": "Square",    "icon": "[##]", "sides": 4,  "color": (100, 150, 255)},
    {"name": "Rectangle", "icon": "[==]", "sides": 4,  "color": (180, 100, 255)},
]

SHAPE_NAMES = [s["name"] for s in SHAPES]


def get_shape_info(name: str) -> Optional[Dict]:
    """Get shape metadata by name."""
    for s in SHAPES:
        if s["name"].lower() == name.lower():
            return s
    return None


# ===================================================================
# POLYGON HELPERS
# ===================================================================

def _create_regular_polygon(center, radius, sides, rotation=-90):
    """Generate vertices of a regular polygon."""
    pts = []
    for i in range(sides):
        angle = math.radians((360 / sides) * i + rotation)
        x = int(center[0] + radius * math.cos(angle))
        y = int(center[1] + radius * math.sin(angle))
        pts.append([x, y])
    return np.array(pts, dtype=np.int32)


# ===================================================================
# REFERENCE CONTOUR GENERATOR
# ===================================================================

def _generate_reference_contour(shape_name: str, size: int = 300) -> Optional[object]:
    """Generate an ideal reference contour for a shape.

    Uses a larger canvas (300px) and CHAIN_APPROX_NONE for richer
    contour point data, yielding more accurate Hu moment matching.
    """
    if not CV2_AVAILABLE:
        return None

    canvas = np.zeros((size, size), dtype=np.uint8)
    center = (size // 2, size // 2)
    radius = size // 2 - 20

    name = shape_name.lower()

    if name == "circle":
        cv2.circle(canvas, center, radius, 255, -1, lineType=cv2.LINE_AA)

    elif name == "triangle":
        pts = _create_regular_polygon(center, radius, 3)
        cv2.fillPoly(canvas, [pts], 255)

    elif name == "square":
        # Axis-aligned square matching real detected squares
        half = int(radius * 0.75)
        pts = np.array([
            [center[0] - half, center[1] - half],
            [center[0] + half, center[1] - half],
            [center[0] + half, center[1] + half],
            [center[0] - half, center[1] + half],
        ], dtype=np.int32)
        cv2.fillPoly(canvas, [pts], 255)

    elif name == "rectangle":
        width = radius
        height = int(radius * 0.55)
        pts = np.array([
            [center[0] - width, center[1] - height],
            [center[0] + width, center[1] - height],
            [center[0] + width, center[1] + height],
            [center[0] - width, center[1] + height],
        ])
        cv2.fillPoly(canvas, [pts], 255)

    else:
        return None

    # Extract contour and simplify with approxPolyDP to match how real
    # detected contours are simplified — makes matchShapes scores comparable
    contours, _ = cv2.findContours(
        canvas, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
    )
    if not contours:
        return None

    contour = max(contours, key=cv2.contourArea)
    epsilon = 0.01 * cv2.arcLength(contour, True)
    contour = cv2.approxPolyDP(contour, epsilon, True)
    return contour


# ===================================================================
# GEOMETRY HELPERS
# ===================================================================

def _compute_circularity(contour) -> float:
    """4 * pi * area / perimeter^2 -- 1.0 for a perfect circle."""
    peri = cv2.arcLength(contour, True)
    if peri == 0:
        return 0.0
    area = cv2.contourArea(contour)
    return (4.0 * math.pi * area) / (peri * peri)


def _compute_solidity(contour) -> float:
    """area / convex_hull_area -- 1.0 for convex shapes, <1 for concave."""
    area = cv2.contourArea(contour)
    hull = cv2.convexHull(contour)
    hull_area = cv2.contourArea(hull)
    return area / hull_area if hull_area > 0 else 0.0


def _compute_aspect_ratio(contour) -> float:
    """width / height of the bounding rectangle."""
    _, _, w, h = cv2.boundingRect(contour)
    return float(w) / h if h > 0 else 1.0


def _compute_extent(contour) -> float:
    """area / bounding_rect_area -- how much of bounding box is filled."""
    area = cv2.contourArea(contour)
    _, _, w, h = cv2.boundingRect(contour)
    return area / (w * h) if w * h > 0 else 0.0


def _compute_interior_angles(approx) -> List[float]:
    """Compute interior angles at each vertex of an approximated polygon."""
    pts = approx.reshape(-1, 2)
    n = len(pts)
    if n < 3:
        return []

    angles = []
    for i in range(n):
        p1 = pts[(i - 1) % n].astype(float)
        p2 = pts[i].astype(float)
        p3 = pts[(i + 1) % n].astype(float)

        v1 = p1 - p2
        v2 = p3 - p2

        dot = np.dot(v1, v2)
        mag1 = np.linalg.norm(v1)
        mag2 = np.linalg.norm(v2)

        if mag1 == 0 or mag2 == 0:
            angles.append(0)
            continue

        cos_angle = np.clip(dot / (mag1 * mag2), -1.0, 1.0)
        angle_deg = math.degrees(math.acos(cos_angle))
        angles.append(angle_deg)

    return angles


def _count_convexity_defects(contour) -> int:
    """Count significant convexity defects (deep concavities like star points)."""
    try:
        hull = cv2.convexHull(contour, returnPoints=False)
        if hull is None or len(hull) < 4:
            return 0
        defects = cv2.convexityDefects(contour, hull)
        if defects is None:
            return 0

        # Depth threshold: only count significant defects
        peri = cv2.arcLength(contour, True)
        depth_thresh = peri * 0.04  # 4% of perimeter

        count = 0
        for d in defects:
            _, _, _, depth = d[0]
            if depth / 256.0 > depth_thresh:
                count += 1
        return count
    except Exception:
        return 0


def _smooth_contour(contour, sigma: float = 3.0):
    """Smooth a contour using Gaussian filtering on its coordinates.

    Reduces jagged edges from noisy camera input, stabilising both
    vertex counting and interior-angle computation.
    """
    try:
        pts = contour.reshape(-1, 2).astype(float)
        if len(pts) < 5:
            return contour

        # Gaussian smoothing on x and y independently (cyclic)
        from scipy.ndimage import gaussian_filter1d
        x_smooth = gaussian_filter1d(pts[:, 0], sigma=sigma, mode='wrap')
        y_smooth = gaussian_filter1d(pts[:, 1], sigma=sigma, mode='wrap')

        smoothed = np.column_stack([x_smooth, y_smooth]).astype(np.int32)
        return smoothed.reshape(-1, 1, 2)
    except ImportError:
        # Fallback: use OpenCV approxPolyDP with very small epsilon
        peri = cv2.arcLength(contour, True)
        return cv2.approxPolyDP(contour, 0.005 * peri, True)
    except Exception:
        return contour


# ===================================================================
# SHAPE DETECTOR CLASS
# ===================================================================

class ShapeDetector:
    """Detects and classifies shapes from camera frames using OpenCV.

    Lighting-robust pipeline:
      1. CLAHE + LAB normalization for consistent brightness
      2. Bilateral filtering to preserve edges in noisy light
      3. 7 thresholding strategies covering all lighting conditions
      4. Contour smoothing to reduce camera noise
      5. Weighted multi-epsilon vertex counting for stability
      6. Per-shape scoring with strong cross-shape disambiguation
      7. Confidence-weighted temporal smoothing (10-frame window)
    """

    def __init__(self, min_area: int = 2000, blur_kernel: int = 7):
        """
        Args:
            min_area: Minimum contour area to consider (filters noise)
            blur_kernel: Gaussian blur kernel size for pre-processing
        """
        self.min_area = min_area
        self.blur_kernel = blur_kernel

        # CLAHE for adaptive histogram equalization (lighting normalization)
        # Increased clipLimit from 3.0 to 4.0 for better contrast in varied lighting
        # Reduced tileGridSize from (8,8) to (6,6) for finer local adaptation
        self._clahe = cv2.createCLAHE(
            clipLimit=4.0, tileGridSize=(6, 6)
        ) if CV2_AVAILABLE else None

        # Pre-generate reference contours for matching
        self.reference_contours: Dict[str, object] = {}
        if CV2_AVAILABLE:
            for shape in SHAPES:
                ref = _generate_reference_contour(shape["name"])
                if ref is not None:
                    self.reference_contours[shape["name"]] = ref

        # Detection smoothing -- confidence-weighted history for stability
        self._history: List[Tuple[str, float]] = []  # (shape_name, confidence)
        self._history_size = 25  # Increased from 10 to 25 (0.83 seconds at 30 FPS)
        
        # Hysteresis mechanism for stable detection
        self._current_stable_shape: Optional[str] = None
        self._candidate_shape: Optional[str] = None
        self._candidate_count: int = 0
        self._hysteresis_threshold = 8  # Require 8 consecutive frames to switch
        
        # Confidence smoothing via exponential moving average
        self._confidence_ema: Optional[float] = None
        self._ema_alpha = 0.3

    def _normalize_lighting(self, frame):
        """Normalize lighting using CLAHE on the L-channel of LAB space.

        This equalizes brightness across the frame so that shapes are
        consistently visible regardless of whether the room is bright,
        dim, or has mixed lighting (e.g. shadows, sunlight patches).
        """
        # Convert to LAB color space (L = lightness, A/B = color)
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l_channel, a_channel, b_channel = cv2.split(lab)

        # Apply CLAHE to the lightness channel only
        l_normalized = self._clahe.apply(l_channel)

        # Merge back and convert to BGR
        lab_normalized = cv2.merge([l_normalized, a_channel, b_channel])
        normalized = cv2.cvtColor(lab_normalized, cv2.COLOR_LAB2BGR)
        return normalized

    def _generate_thresholds(self, frame):
        """Generate multiple threshold images using different strategies.

        Each strategy works best under specific lighting conditions:
          1. CLAHE-adaptive: best for uneven lighting / shadows
          2. CLAHE-adaptive (large block): best for gradual gradients
          3. CLAHE-Otsu: best for high contrast (bright room)
          4. Raw adaptive (small block): best for dim / low contrast
          5. Raw adaptive (mean): alternative for mixed lighting
          6. Canny on CLAHE: best for outlined / thin shapes
          7. Canny on raw: fallback for extreme lighting
        """
        # ── Normalize lighting ──
        norm_frame = self._normalize_lighting(frame)
        gray_norm = cv2.cvtColor(norm_frame, cv2.COLOR_BGR2GRAY)

        # Raw grayscale (un-normalized) for fallback strategies
        gray_raw = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # ── Bilateral filter: smooths noise but preserves edges ──
        # Much better than Gaussian blur for shape edges under noise
        # Increased sigmaColor from 75 to 90 for better noise reduction
        # Increased sigmaSpace from 75 to 90 for smoother regions
        bilateral_norm = cv2.bilateralFilter(gray_norm, 9, 90, 90)
        bilateral_raw = cv2.bilateralFilter(gray_raw, 9, 90, 90)

        # Also keep a Gaussian-blurred version for Canny
        gauss_norm = cv2.GaussianBlur(gray_norm, (self.blur_kernel, self.blur_kernel), 0)
        gauss_raw = cv2.GaussianBlur(gray_raw, (self.blur_kernel, self.blur_kernel), 0)

        thresholds = []

        # Strategy 1: CLAHE-normalized + adaptive Gaussian (block=11)
        # Reduced C from 4 to 3 for better edge detection in varied lighting
        t1 = cv2.adaptiveThreshold(
            bilateral_norm, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 11, 3
        )
        thresholds.append(t1)

        # Strategy 2: CLAHE-normalized + adaptive Gaussian (block=21, larger)
        # Reduced C from 5 to 4 for better edge detection
        t2 = cv2.adaptiveThreshold(
            bilateral_norm, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 21, 4
        )
        thresholds.append(t2)

        # Strategy 3: CLAHE-normalized + Otsu
        _, t3 = cv2.threshold(
            bilateral_norm, 0, 255,
            cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )
        thresholds.append(t3)

        # Strategy 4: Raw (un-normalized) + adaptive (small block=11)
        # Reduced C from 3 to 2 for better edge detection in dim lighting
        t4 = cv2.adaptiveThreshold(
            bilateral_raw, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 11, 2
        )
        thresholds.append(t4)

        # Strategy 5: Raw + adaptive MEAN (different algorithm)
        # Reduced C from 5 to 4 for better edge detection
        t5 = cv2.adaptiveThreshold(
            bilateral_raw, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
            cv2.THRESH_BINARY_INV, 15, 4
        )
        thresholds.append(t5)

        # Strategy 6: Canny on CLAHE-normalized (edge-based)
        # Adjusted thresholds from (30, 120) to (25, 100) for better edge detection
        edges_norm = cv2.Canny(gauss_norm, 25, 100)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        t6 = cv2.morphologyEx(edges_norm, cv2.MORPH_CLOSE, kernel, iterations=2)
        thresholds.append(t6)

        # Strategy 7: Canny on raw (wider range for extreme lighting)
        # Adjusted thresholds from (40, 160) to (35, 140) for better edge detection
        edges_raw = cv2.Canny(gauss_raw, 35, 140)
        t7 = cv2.morphologyEx(edges_raw, cv2.MORPH_CLOSE, kernel, iterations=2)
        thresholds.append(t7)

        return thresholds

    def detect_shape(self, frame) -> Tuple[Optional[str], Optional[object], float]:
        """Detect the dominant shape in a camera frame.

        Lighting-robust: runs 7 thresholding strategies and picks
        the one that yields the highest-confidence classification.

        Args:
            frame: BGR camera frame (numpy array)

        Returns:
            (shape_name, contour, confidence) or (None, None, 0.0)
        """
        if not CV2_AVAILABLE:
            return None, None, 0.0

        # Dynamic min_area based on frame size (handles different resolutions)
        h, w = frame.shape[:2]
        frame_area = h * w
        # Increased from 0.005 to 0.008 (0.8% of frame) to filter out background noise
        dynamic_min_area = max(self.min_area, int(frame_area * 0.008))

        # Generate all threshold images
        thresholds = self._generate_thresholds(frame)

        # Try all strategies and pick the best result
        best_result = (None, None, 0.0)

        for thresh in thresholds:
            # Morphological cleanup
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
            cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel, iterations=1)

            # Find contours
            contours, _ = cv2.findContours(
                cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            if not contours:
                continue

            # Filter by area
            valid = [c for c in contours if cv2.contourArea(c) >= dynamic_min_area]
            if not valid:
                continue

            largest = max(valid, key=cv2.contourArea)

            # Reject if contour fills almost the entire frame (background)
            contour_area = cv2.contourArea(largest)
            if contour_area > frame_area * 0.85:
                continue

            # Reject if contour touches frame edges (likely background/frame border)
            x, y, cw, ch = cv2.boundingRect(largest)
            edge_margin = 10  # pixels from edge
            if (x < edge_margin or y < edge_margin or 
                x + cw > w - edge_margin or y + ch > h - edge_margin):
                continue

            # Classify with temporal consistency weighting
            shape_name, confidence = self._classify_contour(largest)
            
            # Temporal consistency weighting: add bonus to current stable shape
            if shape_name == self._current_stable_shape and self._current_stable_shape is not None:
                confidence = min(1.0, confidence + 0.15)  # 15% bonus for current state

            if confidence > best_result[2]:
                best_result = (shape_name, largest, confidence)

        shape_name, contour, confidence = best_result

        # Apply confidence smoothing via exponential moving average
        if confidence > 0:
            if self._confidence_ema is None:
                self._confidence_ema = confidence
            else:
                self._confidence_ema = self._ema_alpha * confidence + (1 - self._ema_alpha) * self._confidence_ema
            smoothed_confidence = self._confidence_ema
        else:
            smoothed_confidence = confidence

        # Hysteresis mechanism: require sustained evidence before switching
        if shape_name and shape_name != "Unknown" and smoothed_confidence >= 0.40:
            if shape_name == self._current_stable_shape:
                # Same as current - reset candidate
                self._candidate_shape = None
                self._candidate_count = 0
            elif shape_name == self._candidate_shape:
                # Accumulate evidence for candidate
                self._candidate_count += 1
                if self._candidate_count >= self._hysteresis_threshold:
                    # Enough evidence - switch to new shape
                    self._current_stable_shape = self._candidate_shape
                    self._candidate_shape = None
                    self._candidate_count = 0
                else:
                    # Not enough evidence yet - keep current stable shape
                    shape_name = self._current_stable_shape if self._current_stable_shape else shape_name
            else:
                # New candidate detected
                self._candidate_shape = shape_name
                self._candidate_count = 1
                # Keep current stable shape until candidate accumulates evidence
                shape_name = self._current_stable_shape if self._current_stable_shape else shape_name
            
            # Add to history for additional smoothing
            self._history.append((shape_name, smoothed_confidence))
            if len(self._history) > self._history_size:
                self._history.pop(0)

            # Use weighted majority vote from recent detections
            smoothed = self._majority_vote()
            if smoothed:
                shape_name = smoothed
                # Update stable shape if majority vote confirms it
                if self._current_stable_shape is None:
                    self._current_stable_shape = shape_name

        return shape_name, contour, smoothed_confidence

    def _majority_vote(self) -> Optional[str]:
        """Return the highest-weighted shape in recent history.

        Each history entry is (shape_name, confidence). We sum the
        confidence weights per shape and pick the one with the
        highest total weight. This prevents low-confidence flickers
        from overriding stable high-confidence detections.
        """
        if not self._history:
            return None

        # Sum confidence weights per shape
        weight_sums: Dict[str, float] = {}
        for name, conf in self._history:
            weight_sums[name] = weight_sums.get(name, 0.0) + conf

        best_shape = max(weight_sums, key=weight_sums.get)

        # Require the winner to have appeared in at least 65% of history (increased from 40%)
        from collections import Counter
        name_counts = Counter(name for name, _ in self._history)
        if name_counts[best_shape] >= max(3, len(self._history) * 0.65):
            return best_shape
        # Fallback to latest detection
        return self._history[-1][0]

    def _hu_moment_score(self, contour, shape_name: str) -> float:
        """Score contour against reference using Hu moment matching.

        Returns a similarity score 0.0-1.0 based on how well the
        contour matches the ideal reference shape.
        """
        if shape_name not in self.reference_contours or not CV2_AVAILABLE:
            return 0.0
        try:
            ref = self.reference_contours[shape_name]
            dist = cv2.matchShapes(contour, ref, cv2.CONTOURS_MATCH_I2, 0)
            # dist is 0 for identical, grows with dissimilarity
            # Map: dist=0 -> 1.0, dist=0.5 -> 0.5, dist>=1.0 -> 0.0
            return max(0.0, 1.0 - dist * 2.0)
        except Exception:
            return 0.0

    def _classify_contour(self, contour) -> Tuple[str, float]:
        """Classify a contour using multi-feature scoring per shape.

        For each candidate shape, compute a weighted score based on
        features most relevant to that specific shape. Integrates
        Hu moment reference matching for additional discrimination.
        Return the shape with the highest score.
        """
        # ── Core features ──
        # Smooth the contour to reduce noise before classification
        # Use mild sigma to avoid rounding corners of polygons
        smoothed = _smooth_contour(contour, sigma=1.2)
        circularity = _compute_circularity(smoothed)
        solidity = _compute_solidity(smoothed)
        aspect_ratio = _compute_aspect_ratio(smoothed)
        extent = _compute_extent(smoothed)
        area = cv2.contourArea(smoothed)
        peri = cv2.arcLength(smoothed, True)

        # ── Weighted multi-epsilon approximation ──
        # Middle epsilons (0.02-0.035) are most reliable for physical shapes;
        # extreme values over-simplify or over-fragment vertices.
        # Tighter weight distribution to prioritize the most reliable epsilons.
        eps_weights = {
            0.015: 0.3, 0.02: 1.0, 0.025: 1.8, 0.03: 1.8,
            0.035: 1.2, 0.04: 0.5, 0.05: 0.2,
        }
        vertex_counts = []
        approx_map = {}
        weighted_vertex_votes: Dict[int, float] = {}
        for eps_factor, weight in eps_weights.items():
            epsilon = eps_factor * peri
            approx = cv2.approxPolyDP(smoothed, epsilon, True)
            vc = len(approx)
            vertex_counts.append(vc)
            approx_map[eps_factor] = approx
            weighted_vertex_votes[vc] = weighted_vertex_votes.get(vc, 0.0) + weight

        # Use the vertex count with the highest accumulated weight
        median_vertices = max(weighted_vertex_votes, key=weighted_vertex_votes.get)

        # Use eps=0.025 for angle computation (finer than 0.03)
        best_approx = approx_map.get(0.025, approx_map.get(0.03))

        # Compute angles from the best approximation
        angles = _compute_interior_angles(best_approx) if best_approx is not None else []
        angle_std = float(np.std(angles)) if angles else 999.0
        mean_angle = float(np.mean(angles)) if angles else 0.0

        # ── Consensus vertex count: require agreement across epsilons ──
        # Count how many epsilon trials agree with the median
        consensus_count = sum(1 for v in vertex_counts if v == median_vertices)
        consensus_ratio = consensus_count / len(vertex_counts)

        # ── Hu moment scores against all references ──
        hu_scores: Dict[str, float] = {}
        for shape in SHAPES:
            hu_scores[shape["name"]] = self._hu_moment_score(contour, shape["name"])

        # ── Rotated bounding rect for better aspect ratio ──
        try:
            rect_rot = cv2.minAreaRect(contour)
            rot_w, rot_h = rect_rot[1]
            if rot_h > 0 and rot_w > 0:
                rot_aspect = min(rot_w, rot_h) / max(rot_w, rot_h)
            else:
                rot_aspect = aspect_ratio
        except Exception:
            rot_aspect = aspect_ratio

        # ── Per-shape scoring ──
        scores: Dict[str, float] = {}

        # --- Circle ---
        # High circularity, high solidity, many vertices, near-square aspect
        circle_score = 0.0
        if circularity > 0.82:
            circle_score += 0.38 * min(1.0, circularity / 0.88)
        elif circularity > 0.72:
            circle_score += 0.12
        if solidity > 0.92:
            circle_score += 0.15
        # Circles MUST have many vertices — low vertex count = polygon
        if median_vertices >= 9:
            circle_score += 0.18
        elif median_vertices >= 7:
            circle_score += 0.10
        elif median_vertices == 6:
            circle_score += 0.02  # 6 vertices — weak signal for circle
        elif median_vertices <= 5:
            # 3-5 vertices is definitively a polygon, NOT a circle
            circle_score *= 0.15
        if 0.88 <= rot_aspect <= 1.0:
            circle_score += 0.12
        if extent > 0.74:
            circle_score += 0.10
        # Hu moment bonus
        circle_score += 0.15 * hu_scores.get("Circle", 0)
        # Hard gate: circles must be convex
        if solidity < 0.85:
            circle_score *= 0.3
        scores["Circle"] = circle_score

        # --- Triangle ---
        # 3 vertices, angles summing to ~180, convex, moderate circularity
        tri_score = 0.0
        if median_vertices == 3:
            tri_score += 0.50
        elif median_vertices == 4:
            # Only partial credit if 3 appears in at least 3 epsilon trials
            count_3 = sum(1 for v in vertex_counts if v == 3)
            if count_3 >= 3:
                tri_score += 0.22
            elif count_3 >= 2:
                tri_score += 0.10
            else:
                tri_score += 0.02
        if len(angles) >= 3:
            check_angles = sorted(angles)[:3] if len(angles) > 3 else angles
            angle_sum = sum(check_angles)
            if 160 < angle_sum < 200:
                tri_score += 0.18
            elif 150 < angle_sum < 210:
                tri_score += 0.08
        if solidity > 0.88:
            tri_score += 0.10
        if 0.35 < circularity < 0.65:
            tri_score += 0.10
        if extent > 0.40:
            tri_score += 0.05
        # Consensus bonus: strong agreement across epsilons
        if median_vertices == 3 and consensus_ratio >= 0.6:
            tri_score += 0.08
        tri_score += 0.12 * hu_scores.get("Triangle", 0)
        scores["Triangle"] = tri_score

        # --- Square ---
        # 4 vertices, near-equal aspect ratio, ~90 degree angles
        sq_score = 0.0
        if median_vertices == 4:
            sq_score += 0.25
        elif median_vertices == 5:
            count_4 = sum(1 for v in vertex_counts if v == 4)
            if count_4 >= 3:
                sq_score += 0.12
        # Strict squareness using rotated rect - MUST be nearly square
        if 0.92 <= rot_aspect <= 1.0:
            sq_score += 0.35  # Increased from 0.28 for stronger square signal
        elif 0.88 <= rot_aspect < 0.92:
            sq_score += 0.15  # Reduced from 0.12 - less credit for borderline
        elif 0.85 <= rot_aspect < 0.88:
            sq_score += 0.05  # Minimal credit for barely square
        if len(angles) >= 4:
            check_angles_4 = angles[:4]
            right_angles = sum(1 for a in check_angles_4 if 80 <= a <= 100)
            sq_score += 0.18 * (right_angles / 4.0)
            if angle_std < 8:
                sq_score += 0.12
            elif angle_std < 12:
                sq_score += 0.06
        if solidity > 0.90:
            sq_score += 0.08
        if extent > 0.84:
            sq_score += 0.07
        # Consensus bonus
        if median_vertices == 4 and consensus_ratio >= 0.5:
            sq_score += 0.06
        sq_score += 0.15 * hu_scores.get("Square", 0)
        scores["Square"] = sq_score

        # --- Rectangle ---
        # 4 vertices, elongated aspect ratio, ~90 degree angles
        rect_score = 0.0
        if median_vertices == 4:
            rect_score += 0.22
        elif median_vertices == 5:
            count_4 = sum(1 for v in vertex_counts if v == 4)
            if count_4 >= 3:
                rect_score += 0.10
        # Elongation using rotated rect (must be clearly non-square)
        # Strengthened requirements to avoid confusion with square
        if rot_aspect < 0.60:
            rect_score += 0.38  # Increased from 0.32 for very elongated
        elif rot_aspect < 0.70:
            rect_score += 0.28  # Increased from 0.22 for clearly elongated
        elif rot_aspect < 0.80:
            rect_score += 0.15  # Increased from 0.10 for moderately elongated
        elif rot_aspect < 0.88:
            rect_score += 0.05  # Minimal credit for barely elongated
        # No rectangle bonus if nearly square (>= 0.88)
        if len(angles) >= 4:
            check_angles_4r = angles[:4]
            right_angles = sum(1 for a in check_angles_4r if 80 <= a <= 100)
            rect_score += 0.18 * (right_angles / 4.0)
            if angle_std < 10:
                rect_score += 0.08
        if solidity > 0.88:
            rect_score += 0.07
        if extent > 0.80:
            rect_score += 0.07
        # Consensus bonus
        if median_vertices == 4 and consensus_ratio >= 0.5:
            rect_score += 0.05
        rect_score += 0.20 * hu_scores.get("Rectangle", 0)
        scores["Rectangle"] = rect_score

        # ── Mutual suppression for confusable pairs ──

        # Circle vs Square/Rectangle: if 4 vertices with right angles, NOT a circle
        if median_vertices == 4 and len(angles) >= 4:
            right_angles_4 = sum(1 for a in angles[:4] if 75 <= a <= 105)
            if right_angles_4 >= 3:
                # Strong quadrilateral signal — suppress Circle hard
                scores["Circle"] *= 0.20
        elif 3 <= median_vertices <= 5:
            # Any low vertex count polygon — suppress Circle
            scores["Circle"] *= 0.30

        # Square vs Rectangle: graduated suppression based on aspect ratio
        # Strengthened to create clearer boundary at 0.88
        if rot_aspect >= 0.92:
            # Very square — strongly suppress Rectangle
            scores["Rectangle"] *= 0.15  # Reduced from 0.25 for stronger suppression
        elif rot_aspect >= 0.88:
            # Square-ish — suppress Rectangle moderately
            scores["Rectangle"] *= 0.30  # Reduced from graduated formula
        elif rot_aspect <= 0.70:
            # Clearly elongated — strongly suppress Square
            scores["Square"] *= 0.15  # Reduced from 0.25 for stronger suppression
        elif rot_aspect <= 0.80:
            # Elongated — suppress Square moderately
            scores["Square"] *= 0.30  # Reduced from graduated formula
        elif 0.80 < rot_aspect < 0.88:
            # Ambiguous zone (0.80-0.88) — suppress both slightly, let other features decide
            scores["Square"] *= 0.70
            scores["Rectangle"] *= 0.70

        # ── Pick the winner ──
        sorted_shapes = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        best_shape, best_score = sorted_shapes[0]
        second_score = sorted_shapes[1][1] if len(sorted_shapes) > 1 else 0.0

        # Reject if confidence is too low
        # Reduced back to 0.35 for better detection (was 0.40, too strict)
        if best_score < 0.35:
            return "Unknown", best_score

        # Map score to confidence range (0.40 -> 0.5, 1.0 -> 1.0)
        confidence = min(1.0, 0.5 + (best_score - 0.40) * (0.5 / 0.60))

        # Penalize confidence when margin between 1st and 2nd is thin
        margin = best_score - second_score
        if margin < 0.08:
            confidence *= 0.75
        elif margin < 0.12:
            confidence *= 0.85
        elif margin < 0.18:
            confidence *= 0.92

        return best_shape, round(confidence, 3)

    def match_shape(self, detected_name: str, target_name: str,
                    detected_contour=None) -> float:
        """Compute similarity between detected shape and target shape.

        Uses a combination of:
        1. Name match bonus (exact match)
        2. cv2.matchShapes() contour comparison (if contours available)
        3. Vertex-count proximity

        Returns:
            Similarity score 0.0 to 1.0
        """
        if detected_name is None:
            return 0.0

        # Base score from name match
        if detected_name.lower() == target_name.lower():
            base_score = 0.75
        else:
            # Partial credit for similar shapes
            detected_info = get_shape_info(detected_name)
            target_info = get_shape_info(target_name)

            if detected_info and target_info:
                side_diff = abs(detected_info["sides"] - target_info["sides"])
                base_score = max(0.0, 0.3 - side_diff * 0.1)
            else:
                base_score = 0.0

        # Contour match bonus (if contours are available)
        contour_bonus = 0.0
        if (detected_contour is not None and
                target_name in self.reference_contours and
                CV2_AVAILABLE):
            ref_contour = self.reference_contours[target_name]
            match_dist = cv2.matchShapes(
                detected_contour, ref_contour, cv2.CONTOURS_MATCH_I2, 0
            )
            # Convert distance to similarity (inverse relationship)
            contour_bonus = max(0.0, 0.25 - match_dist * 0.5)

        total = min(1.0, base_score + contour_bonus)
        return round(total, 3)

    def draw_detection(self, frame, contour, shape_name: str,
                       similarity: float):
        """Draw detection overlay on the frame."""
        if not CV2_AVAILABLE or contour is None:
            return

        info = get_shape_info(shape_name)
        color = info["color"] if info else (255, 255, 255)
        bgr_color = (color[2], color[1], color[0])

        # Draw contour
        cv2.drawContours(frame, [contour], -1, bgr_color, 3)

        # Label with shape name and confidence
        x, y, w, h = cv2.boundingRect(contour)
        label = f"{shape_name} ({similarity*100:.0f}%)"
        cv2.putText(frame, label, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, bgr_color, 2)

        # Draw center cross
        cx = x + w // 2
        cy = y + h // 2
        cross_size = 15
        cv2.line(frame, (cx - cross_size, cy), (cx + cross_size, cy), bgr_color, 2)
        cv2.line(frame, (cx, cy - cross_size), (cx, cy + cross_size), bgr_color, 2)
