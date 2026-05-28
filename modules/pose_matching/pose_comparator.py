"""
Pose Comparator — MediaPipe Pose Landmark Extraction & Comparison
==================================================================
Extracts 33 body landmarks via MediaPipe Pose, normalizes them,
and computes similarity against target poses using cosine distance.

Algorithm:
    1. Extract 33 landmarks from live feed
    2. Normalize to 0-1 range (relative to bounding box)
    3. Compute cosine similarity per joint-vector pair
    4. Average similarity → match score
    5. Score > MATCH_THRESHOLD (0.85) → pose matches
"""

import math
import json
import os
import numpy as np
from typing import Optional, Dict, List, Tuple, Any

try:
    import mediapipe as mp
    MP_AVAILABLE = True
except ImportError:
    MP_AVAILABLE = False
    print("[PoseComparator] WARNING: mediapipe not installed. Pose matching will not work.")


# ─── Constants ────────────────────────────────────────────
ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "poses")

# Key landmark indices for comparison (ignoring face mesh details)
# Using major body joints only for more stable comparison
KEY_LANDMARKS = [
    11, 12,  # shoulders
    13, 14,  # elbows
    15, 16,  # wrists
    23, 24,  # hips
    25, 26,  # knees
    27, 28,  # ankles
]

# Joint connections for skeleton drawing
SKELETON_CONNECTIONS = [
    (11, 13), (13, 15),  # left arm
    (12, 14), (14, 16),  # right arm
    (11, 12),            # shoulders
    (11, 23), (12, 24),  # torso
    (23, 24),            # hips
    (23, 25), (25, 27),  # left leg
    (24, 26), (26, 28),  # right leg
]


class PoseComparator:
    """Extracts and compares body pose landmarks using MediaPipe."""

    def __init__(self, match_threshold: float = 0.82, min_detection_confidence: float = 0.5):
        """Initialize the pose comparator.

        Args:
            match_threshold: Cosine similarity threshold for a match (0-1).
            min_detection_confidence: MediaPipe detection confidence threshold.
        """
        self.match_threshold = match_threshold
        self.min_detection_confidence = min_detection_confidence

        self._pose = None
        if MP_AVAILABLE:
            self._pose = mp.solutions.pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                smooth_landmarks=True,
                min_detection_confidence=min_detection_confidence,
                min_tracking_confidence=0.5,
            )

        self._target_poses: Dict[str, Dict[str, Any]] = {}
        self._load_target_poses()

    def _load_target_poses(self) -> None:
        """Load all target pose JSON files from assets/poses/."""
        if not os.path.exists(ASSETS_DIR):
            os.makedirs(ASSETS_DIR, exist_ok=True)
            print(f"[PoseComparator] Created poses directory: {ASSETS_DIR}")
            return

        count = 0
        for filename in sorted(os.listdir(ASSETS_DIR)):
            if not filename.endswith('.json'):
                continue
            filepath = os.path.join(ASSETS_DIR, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                pose_name = data.get("name", filename.replace('.json', ''))
                self._target_poses[pose_name] = data
                count += 1
            except (json.JSONDecodeError, KeyError) as e:
                print(f"[PoseComparator] Warning: Skipping {filename}: {e}")

        print(f"[PoseComparator] Loaded {count} target poses")

    def get_target_poses(self) -> List[str]:
        """Return list of available target pose names."""
        return list(self._target_poses.keys())

    def get_target_pose(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a specific target pose by name."""
        return self._target_poses.get(name)

    def extract_landmarks(self, frame: 'np.ndarray') -> Optional[List[Tuple[float, float, float]]]:
        """Extract 33 pose landmarks from a BGR frame.

        Args:
            frame: BGR image from camera.

        Returns:
            List of 33 (x, y, visibility) tuples, or None if no pose found.
        """
        if self._pose is None:
            return None

        import cv2
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._pose.process(rgb)

        if not results.pose_landmarks:
            return None

        landmarks = []
        for lm in results.pose_landmarks.landmark:
            landmarks.append((lm.x, lm.y, lm.visibility))

        return landmarks

    def normalize_landmarks(self, landmarks: List[Tuple[float, float, float]]) -> List[Tuple[float, float]]:
        """Normalize landmarks to a consistent scale.

        Normalizes relative to the hip-shoulder bounding box so that
        body size doesn't affect comparison.

        Args:
            landmarks: Raw (x, y, visibility) landmarks.

        Returns:
            Normalized (x, y) landmarks for key joints only.
        """
        # Use shoulders and hips as reference frame
        l_shoulder = landmarks[11]
        r_shoulder = landmarks[12]
        l_hip = landmarks[23]
        r_hip = landmarks[24]

        # Center point (mid-torso)
        cx = (l_shoulder[0] + r_shoulder[0] + l_hip[0] + r_hip[0]) / 4
        cy = (l_shoulder[1] + r_shoulder[1] + l_hip[1] + r_hip[1]) / 4

        # Scale factor (shoulder width)
        shoulder_width = math.sqrt(
            (r_shoulder[0] - l_shoulder[0]) ** 2 +
            (r_shoulder[1] - l_shoulder[1]) ** 2
        )

        if shoulder_width < 0.01:
            shoulder_width = 0.01  # Prevent division by zero

        # Normalize key landmarks
        normalized = []
        for idx in KEY_LANDMARKS:
            lm = landmarks[idx]
            nx = (lm[0] - cx) / shoulder_width
            ny = (lm[1] - cy) / shoulder_width
            normalized.append((nx, ny))

        return normalized

    def compare(self, live_landmarks: List[Tuple[float, float, float]], target_name: str) -> float:
        """Compare live landmarks against a target pose.

        Args:
            live_landmarks: 33 raw landmarks from MediaPipe.
            target_name: Name of the target pose to compare against.

        Returns:
            Similarity score (0.0 to 1.0). Higher = better match.
        """
        target = self._target_poses.get(target_name)
        if not target:
            return 0.0

        target_keypoints = target.get("keypoints", [])
        if not target_keypoints:
            return 0.0

        # Normalize live landmarks
        live_norm = self.normalize_landmarks(live_landmarks)

        # Build target vector from stored keypoints
        target_norm = [(kp["x"], kp["y"]) for kp in target_keypoints]

        if len(live_norm) != len(target_norm):
            return 0.0

        # Cosine similarity
        return self._cosine_similarity(live_norm, target_norm)

    def _cosine_similarity(
        self,
        a: List[Tuple[float, float]],
        b: List[Tuple[float, float]]
    ) -> float:
        """Compute cosine similarity between two sets of 2D points.

        Flattens both sets to vectors and computes the cosine of
        the angle between them.

        Returns:
            Similarity value from 0.0 to 1.0.
        """
        vec_a = np.array([coord for pt in a for coord in pt], dtype=np.float64)
        vec_b = np.array([coord for pt in b for coord in pt], dtype=np.float64)

        dot = np.dot(vec_a, vec_b)
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)

        if norm_a < 1e-8 or norm_b < 1e-8:
            return 0.0

        similarity = float(dot / (norm_a * norm_b))
        # Clamp to [0, 1]
        return max(0.0, min(1.0, similarity))

    def is_match(self, similarity: float) -> bool:
        """Check if a similarity score counts as a match."""
        return similarity >= self.match_threshold

    def get_skeleton_for_drawing(
        self, landmarks: List[Tuple[float, float, float]], frame_w: int, frame_h: int
    ) -> Tuple[List[Tuple[int, int]], List[Tuple[Tuple[int, int], Tuple[int, int]]]]:
        """Convert landmarks to pixel coordinates for drawing.

        Returns:
            - points: List of (px, py) for each of the 33 landmarks
            - connections: List of ((px1,py1), (px2,py2)) line segments
        """
        points = []
        for lm in landmarks:
            px = int(lm[0] * frame_w)
            py = int(lm[1] * frame_h)
            points.append((px, py))

        connections = []
        for i, j in SKELETON_CONNECTIONS:
            if i < len(points) and j < len(points):
                connections.append((points[i], points[j]))

        return points, connections

    def release(self) -> None:
        """Release MediaPipe resources."""
        if self._pose:
            self._pose.close()
            self._pose = None

    def __del__(self) -> None:
        try:
            self.release()
        except Exception:
            pass
