"""
ImpactDetector — Ball Impact Detection
========================================
Detects when a ball hits a surface by analyzing velocity drops.
Includes debounce logic and state machine to prevent false triggers.

Usage:
    from src.detection.impact_detector import ImpactDetector
    impact = ImpactDetector()
    if impact.check(velocity, position):
        print(f"Impact at {impact.get_impact_position()}")
"""

import time
from typing import Optional, Tuple
from enum import Enum


class DetectionState(Enum):
    """State machine for impact detection."""
    WAITING = "waiting"           # No ball detected
    BALL_DETECTED = "detected"   # Ball visible, not moving fast
    TRACKING = "tracking"        # Ball moving
    IMPACT = "impact"            # Velocity drop detected
    COOLDOWN = "cooldown"        # Debounce period


class ImpactDetector:
    """Detects ball impact via velocity analysis with debounce.

    Args:
        moving_threshold: Min velocity (px/s) to consider ball "moving".
        impact_velocity_drop: Ratio drop that signals impact.
        debounce_duration: Seconds to ignore after a trigger.
        min_tracking_frames: Min frames of tracking before impact is valid.
    """

    def __init__(
        self,
        moving_threshold: float = 200.0,
        impact_velocity_drop: float = 0.3,
        debounce_duration: float = 0.5,
        min_tracking_frames: int = 3
    ):
        self.moving_threshold = moving_threshold
        self.impact_velocity_drop = impact_velocity_drop
        self.debounce_duration = debounce_duration
        self.min_tracking_frames = min_tracking_frames

        # State
        self._state = DetectionState.WAITING
        self._prev_velocity: float = 0.0
        self._tracking_frames: int = 0
        self._last_trigger_time: float = 0.0
        self._impact_position: Optional[Tuple[int, int]] = None
        self._impact_timestamp: float = 0.0

        # Event log
        self._events: list = []

    def check(self, velocity: float, position: Optional[Tuple[int, int]]) -> bool:
        """Check if an impact occurred this frame.

        Args:
            velocity: Current ball velocity in px/second.
            position: Current ball position (x, y), or None if lost.

        Returns:
            True if a new impact was detected.
        """
        now = time.monotonic()

        # Cooldown check
        if self._state == DetectionState.COOLDOWN:
            if now - self._last_trigger_time >= self.debounce_duration:
                self._state = DetectionState.WAITING
                self._tracking_frames = 0
            return False

        # No ball detected
        if position is None:
            if self._state == DetectionState.TRACKING and self._tracking_frames >= self.min_tracking_frames:
                # Ball was moving and suddenly disappeared — could be impact
                self._trigger_impact(self._last_known_position, now)
                return True
            self._state = DetectionState.WAITING
            self._tracking_frames = 0
            return False

        self._last_known_position = position

        # Ball is moving fast
        if velocity > self.moving_threshold:
            self._state = DetectionState.TRACKING
            self._tracking_frames += 1
            self._prev_velocity = velocity
            return False

        # Ball was moving fast and now slowed down dramatically
        if (self._state == DetectionState.TRACKING and
                self._tracking_frames >= self.min_tracking_frames and
                self._prev_velocity > self.moving_threshold):

            velocity_ratio = velocity / self._prev_velocity if self._prev_velocity > 0 else 1.0

            if velocity_ratio < self.impact_velocity_drop:
                # Impact detected!
                self._trigger_impact(position, now)
                return True

        # Ball visible but not moving fast
        if velocity <= self.moving_threshold:
            self._state = DetectionState.BALL_DETECTED
            self._tracking_frames = 0

        self._prev_velocity = velocity
        return False

    def _trigger_impact(self, position: Tuple[int, int], timestamp: float) -> None:
        """Record an impact event."""
        self._impact_position = position
        self._impact_timestamp = timestamp
        self._last_trigger_time = timestamp
        self._state = DetectionState.COOLDOWN
        self._tracking_frames = 0

        # Log event
        self._events.append({
            "position": position,
            "timestamp": timestamp,
            "velocity_before": self._prev_velocity,
        })

    def get_impact_position(self) -> Optional[Tuple[int, int]]:
        """Get the last impact position."""
        return self._impact_position

    def get_impact_timestamp(self) -> float:
        """Get the last impact timestamp."""
        return self._impact_timestamp

    def get_state(self) -> DetectionState:
        """Get current detection state."""
        return self._state

    def get_events(self) -> list:
        """Get all logged impact events."""
        return self._events

    def reset(self) -> None:
        """Reset detector state."""
        self._state = DetectionState.WAITING
        self._prev_velocity = 0.0
        self._tracking_frames = 0
        self._impact_position = None
