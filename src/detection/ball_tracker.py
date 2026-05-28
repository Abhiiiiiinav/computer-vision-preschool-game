"""
BallTracker — Ball Tracking Module
=====================================
Tracks ball across frames with trajectory, smoothing, velocity, and occlusion handling.

Usage:
    from src.detection.ball_tracker import BallTracker
    tracker = BallTracker()
    tracker.update((320, 240))
    velocity = tracker.get_velocity()
    trajectory = tracker.get_trajectory()
"""

import cv2
import time
import math
import numpy as np
from collections import deque
from typing import Optional, Tuple, List


class BallTracker:
    """Tracks a detected ball across frames with smoothing and velocity.

    Args:
        buffer_size: Max trajectory points to store.
        smoothing_window: Number of frames for moving average.
        max_distance: Max pixel movement between frames for same object.
        occlusion_tolerance: Frames to tolerate lost tracking.
    """

    def __init__(
        self,
        buffer_size: int = 64,
        smoothing_window: int = 7,
        max_distance: float = 200.0,
        occlusion_tolerance: int = 15
    ):
        self.buffer_size = buffer_size
        self.smoothing_window = smoothing_window
        self.max_distance = max_distance
        self.occlusion_tolerance = occlusion_tolerance

        # Trajectory buffer
        self._trajectory: deque = deque(maxlen=buffer_size)
        self._raw_positions: deque = deque(maxlen=smoothing_window)

        # State
        self._current_pos: Optional[Tuple[int, int]] = None
        self._previous_pos: Optional[Tuple[int, int]] = None
        self._velocity: float = 0.0
        self._frames_lost: int = 0
        self._tracking: bool = False

        # Timing
        self._last_update_time: float = 0.0
        self._prev_update_time: float = 0.0

    def update(self, centroid: Optional[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
        """Update tracker with new detection.

        Args:
            centroid: Detected ball center (x, y), or None if not detected.

        Returns:
            Smoothed position (x, y), or None if tracking lost.
        """
        now = time.monotonic()

        if centroid is not None:
            # Check if this is the same object (distance check)
            if self._current_pos is not None:
                dist = self._distance(self._current_pos, centroid)
                if dist > self.max_distance:
                    # Too far — could be a different object. Reset.
                    self.reset()

            # Store raw position
            self._raw_positions.append(centroid)

            # Compute smoothed position
            smoothed = self._smooth_position()

            # Update velocity
            self._previous_pos = self._current_pos
            self._prev_update_time = self._last_update_time
            self._current_pos = smoothed
            self._last_update_time = now

            if self._previous_pos is not None:
                dt = now - self._prev_update_time
                dist = self._distance(self._previous_pos, self._current_pos)
                self._velocity = dist / dt if dt > 0 else 0.0

            # Add to trajectory
            self._trajectory.append(smoothed)
            self._frames_lost = 0
            self._tracking = True

            return smoothed

        else:
            # Ball not detected this frame
            self._frames_lost += 1

            if self._frames_lost > self.occlusion_tolerance:
                # Lost tracking
                self._tracking = False
                self._velocity = 0.0
                return None
            else:
                # Brief occlusion — return last known position
                return self._current_pos

    def get_velocity(self) -> float:
        """Get current velocity in pixels/second."""
        return self._velocity

    def get_velocity_pxframe(self) -> float:
        """Get velocity in pixels/frame (approximate)."""
        if self._previous_pos and self._current_pos:
            return self._distance(self._previous_pos, self._current_pos)
        return 0.0

    def get_position(self) -> Optional[Tuple[int, int]]:
        """Get current smoothed position."""
        return self._current_pos

    def get_trajectory(self) -> List[Tuple[int, int]]:
        """Get trajectory as list of points."""
        return list(self._trajectory)

    def is_tracking(self) -> bool:
        """Check if currently tracking a ball."""
        return self._tracking

    def get_frames_lost(self) -> int:
        """Get number of consecutive frames without detection."""
        return self._frames_lost

    def reset(self) -> None:
        """Reset tracker state."""
        self._trajectory.clear()
        self._raw_positions.clear()
        self._current_pos = None
        self._previous_pos = None
        self._velocity = 0.0
        self._frames_lost = 0
        self._tracking = False

    def draw_trajectory(self, frame: np.ndarray,
                        color: Tuple[int, int, int] = (0, 255, 255),
                        thickness: int = 2) -> np.ndarray:
        """Draw trajectory trail on frame.

        Args:
            frame: Frame to draw on.
            color: Trail color (BGR).
            thickness: Line thickness.

        Returns:
            Frame with trajectory drawn.
        """
        output = frame.copy()
        points = self.get_trajectory()

        for i in range(1, len(points)):
            if points[i - 1] is None or points[i] is None:
                continue

            # Fade older points (thinner lines)
            t = int(thickness * (i / len(points)))
            t = max(1, t)

            cv2.line(output, points[i - 1], points[i], color, t)

        return output

    def _smooth_position(self) -> Tuple[int, int]:
        """Compute moving average of recent positions."""
        if not self._raw_positions:
            return (0, 0)

        xs = [p[0] for p in self._raw_positions]
        ys = [p[1] for p in self._raw_positions]

        return (int(np.mean(xs)), int(np.mean(ys)))

    @staticmethod
    def _distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
        """Euclidean distance between two points."""
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)
