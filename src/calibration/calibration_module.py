"""
CalibrationModule - Homography-based Coordinate Transformation
================================================================
Transforms camera coordinates to projected surface coordinates using
homography matrix computed from 4-point correspondences.

Usage:
    from src.calibration.calibration_module import CalibrationModule
    
    cal = CalibrationModule()
    
    # Calibrate with 4 point pairs
    camera_pts = [(100, 100), (500, 100), (500, 400), (100, 400)]
    surface_pts = [(0, 0), (1920, 0), (1920, 1080), (0, 1080)]
    cal.calibrate(camera_pts, surface_pts)
    
    # Transform points
    surface_pos = cal.transform_point((300, 250))
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional


class CalibrationModule:
    """Manages camera-to-surface coordinate transformation via homography.
    
    This module computes and applies a homography transformation matrix
    to map camera pixel coordinates to projected surface coordinates.
    Requires at least 4 point correspondences for calibration.
    """
    
    def __init__(self):
        """Initialize CalibrationModule with no calibration data."""
        self._homography: Optional[np.ndarray] = None
        self._is_calibrated: bool = False
    
    def calibrate(
        self, 
        camera_points: List[Tuple[int, int]], 
        surface_points: List[Tuple[int, int]]
    ) -> bool:
        """Compute homography matrix from point correspondences.
        
        Args:
            camera_points: List of (x, y) coordinates in camera pixel space.
                          Minimum 4 points required.
            surface_points: Corresponding (x, y) coordinates in projected 
                           surface space. Must match length of camera_points.
        
        Returns:
            True if homography was computed successfully, False otherwise.
        
        Requirements: 5.2
        """
        if len(camera_points) < 4 or len(surface_points) < 4:
            return False
        
        if len(camera_points) != len(surface_points):
            return False
        
        # Convert to numpy arrays
        src = np.array(camera_points, dtype=np.float32)
        dst = np.array(surface_points, dtype=np.float32)
        
        # Compute homography using RANSAC for robustness
        H, mask = cv2.findHomography(src, dst, method=0)
        
        if H is None:
            self._is_calibrated = False
            return False
        
        self._homography = H
        self._is_calibrated = True
        return True
    
    def transform_point(
        self, 
        camera_point: Tuple[float, float]
    ) -> Tuple[float, float]:
        """Transform camera coordinate to surface coordinate.
        
        Args:
            camera_point: (x, y) coordinate in camera pixel space.
        
        Returns:
            (x, y) coordinate in projected surface space.
        
        Raises:
            RuntimeError: If calibration has not been performed.
        
        Performance: <2ms per transformation (Requirement 5.7)
        Requirements: 5.6
        """
        if not self._is_calibrated or self._homography is None:
            raise RuntimeError("Calibration required before transformation")
        
        # Prepare point for cv2.perspectiveTransform (requires 3D array)
        pt = np.array([[[camera_point[0], camera_point[1]]]], dtype=np.float32)
        
        # Apply homography transformation
        transformed = cv2.perspectiveTransform(pt, self._homography)
        
        # Extract result
        x, y = transformed[0][0]
        return (float(x), float(y))
    
    def load_homography(self, matrix: np.ndarray) -> None:
        """Load pre-computed homography matrix.
        
        Args:
            matrix: 3x3 homography matrix as numpy array.
        
        Requirements: 5.3, 5.4
        """
        if matrix is None:
            self._homography = None
            self._is_calibrated = False
            return
        
        if matrix.shape != (3, 3):
            raise ValueError(f"Homography matrix must be 3x3, got {matrix.shape}")
        
        self._homography = matrix.copy()
        self._is_calibrated = True
    
    def get_homography(self) -> Optional[np.ndarray]:
        """Get current homography matrix for persistence.
        
        Returns:
            3x3 homography matrix as numpy array, or None if not calibrated.
        
        Requirements: 5.3, 5.4
        """
        if self._homography is None:
            return None
        return self._homography.copy()
    
    def is_calibrated(self) -> bool:
        """Check if calibration data is available.
        
        Returns:
            True if calibration has been performed or loaded, False otherwise.
        
        Requirements: 5.5
        """
        return self._is_calibrated
