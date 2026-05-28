"""Core data models for the Enhanced Ball Tracking System."""

from dataclasses import dataclass
from enum import Enum
from typing import Tuple, Optional


# Type aliases
Position = Tuple[float, float]


@dataclass
class ImpactEvent:
    """Represents a ball impact event on the grid."""
    grid_index: int  # 0-8
    timestamp: float  # Unix timestamp
    camera_position: Position
    surface_position: Position


@dataclass
class DetectionResult:
    """Result of ball detection in a single frame."""
    centroid: Optional[Position]
    contour_area: float
    processing_time_ms: float


@dataclass
class SystemState:
    """Current state of the ball tracking system."""
    is_running: bool
    fps: float
    frame_count: int
    detection_rate: float  # Percentage of frames with successful detection
    last_error: Optional[str]
    impact_count: int


class ImpactState(Enum):
    """State machine states for impact detection."""
    IDLE = "idle"
    MONITORING = "monitoring"
    DEBOUNCE = "debounce"


class CameraState(Enum):
    """State machine states for camera module."""
    UNINITIALIZED = "uninitialized"
    RUNNING = "running"
    ERROR = "error"
    RECONNECTING = "reconnecting"
