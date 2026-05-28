"""
TrackingModule - Ball Trajectory Tracking
==========================================
Maintains trajectory history, smooths positions, and calculates velocity.

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6
"""

from collections import deque
from typing import Optional, Tuple, List
import numpy as np


class TrackingModule:
    """Tracks ball trajectory with smoothing and velocity calculation.
    
    Args:
        history_size: Maximum number of positions to store in trajectory (default: 30)
        smoothing_window: Number of recent positions for moving average (default: 5)
    """
    
    def __init__(self, history_size: int = 30, smoothing_window: int = 5):
        self.history_size = history_size
        self.smoothing_window = smoothing_window
        
        # Circular buffer for trajectory (Requirement 3.2)
        self.trajectory: deque = deque(maxlen=history_size)
        
        # Counter for consecutive null detections (Requirement 3.4)
        self.null_count: int = 0
    
    def update(self, position: Optional[Tuple[int, int]]) -> None:
        """Update trajectory with new position.
        
        Args:
            position: Ball centroid (x, y) or None if not detected
            
        Requirements:
            - 3.1: Append position to trajectory history
            - 3.4: Clear trajectory after 10 consecutive null detections
        """
        if position is not None:
            # Requirement 3.1: Append position to trajectory history
            self.trajectory.append(position)
            self.null_count = 0
        else:
            # Track consecutive null detections
            self.null_count += 1
            
            # Requirement 3.4: Auto-clear after 10 null detections
            if self.null_count >= 10:
                self.clear()
    
    def get_smoothed_position(self) -> Optional[Tuple[float, float]]:
        """Get smoothed position using moving average.
        
        Returns:
            Smoothed (x, y) position or None if insufficient data
            
        Requirements:
            - 3.3: Apply smoothing to reduce jitter
        """
        if len(self.trajectory) == 0:
            return None
        
        # Use last N positions for smoothing (up to smoothing_window)
        recent_positions = list(self.trajectory)[-self.smoothing_window:]
        
        # Calculate moving average
        x_coords = [pos[0] for pos in recent_positions]
        y_coords = [pos[1] for pos in recent_positions]
        
        smoothed_x = sum(x_coords) / len(x_coords)
        smoothed_y = sum(y_coords) / len(y_coords)
        
        return (smoothed_x, smoothed_y)
    
    def get_velocity(self) -> Optional[Tuple[float, float]]:
        """Calculate ball velocity vector.
        
        Returns:
            Velocity (vx, vy) in pixels per frame or None if insufficient data
            
        Requirements:
            - 3.5: Calculate velocity when trajectory has at least 5 positions
        """
        if len(self.trajectory) < 5:
            return None
        
        # Use last 5 positions for velocity calculation
        recent_positions = list(self.trajectory)[-5:]
        
        # Simple delta method: (last - first) / number of frames
        first_pos = recent_positions[0]
        last_pos = recent_positions[-1]
        num_frames = len(recent_positions) - 1
        
        vx = (last_pos[0] - first_pos[0]) / num_frames
        vy = (last_pos[1] - first_pos[1]) / num_frames
        
        return (vx, vy)
    
    def get_trajectory(self) -> List[Tuple[int, int]]:
        """Get full trajectory history.
        
        Returns:
            List of all positions in trajectory
            
        Requirements:
            - 3.6: Provide trajectory to other components
        """
        return list(self.trajectory)
    
    def clear(self) -> None:
        """Clear trajectory history and reset null count."""
        self.trajectory.clear()
        self.null_count = 0
