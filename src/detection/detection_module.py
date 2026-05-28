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
"""

import cv2
import numpy as np
import time
from typing import Optional, Tuple
from src.models import DetectionResult


class DetectionModule:
    """Detects ball presence and position using HSV color segmentation.
    
    This class implements the detection pipeline specified in the design document:
    1. Convert BGR to HSV
    2. Apply color threshold with cv2.inRange
    3. Erosion (kernel=3x3, iterations=2)
    4. Dilation (kernel=3x3, iterations=2)
    5. Find contours with cv2.RETR_EXTERNAL
    6. Filter by min_contour_area
    7. Select largest contour
    8. Calculate centroid using cv2.moments
    
    Performance target: <15ms per frame
    
    Args:
        hsv_lower: Lower HSV threshold as numpy array [H, S, V]
        hsv_upper: Upper HSV threshold as numpy array [H, S, V]
        min_contour_area: Minimum contour area to consider as valid ball
    """
    
    def __init__(
        self,
        hsv_lower: np.ndarray,
        hsv_upper: np.ndarray,
        min_contour_area: int
    ):
        """Initialize the Detection Module with HSV thresholds.
        
        Args:
            hsv_lower: Lower HSV bound [H, S, V] where H: 0-180, S: 0-255, V: 0-255
            hsv_upper: Upper HSV bound [H, S, V] where H: 0-180, S: 0-255, V: 0-255
            min_contour_area: Minimum contour area in pixels
        """
        self.hsv_lower = np.array(hsv_lower, dtype=np.uint8)
        self.hsv_upper = np.array(hsv_upper, dtype=np.uint8)
        self.min_contour_area = min_contour_area
        
        # Create morphological kernel (3x3) as specified in design
        self.morph_kernel = np.ones((3, 3), np.uint8)
    
    def detect(self, frame: np.ndarray) -> DetectionResult:
        """Detect ball in frame and return centroid or None.
        
        Implements the complete detection pipeline:
        - BGR to HSV conversion (Requirement 2.1)
        - HSV color thresholding (Requirement 2.2)
        - Morphological operations for noise removal (Requirement 2.3)
        - Contour detection (Requirement 2.4)
        - Largest contour selection (Requirement 2.5)
        - Centroid calculation (Requirement 2.6)
        - Null result if no valid contour (Requirement 2.7)
        
        Performance target: <15ms per frame (Requirement 2.8)
        
        Args:
            frame: BGR input frame from camera
            
        Returns:
            DetectionResult with centroid (x, y) or None, contour area, and processing time
        """
        start_time = time.perf_counter()
        
        # Step 1: Convert BGR to HSV (Requirement 2.1)
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Step 2: Apply color threshold to create binary mask (Requirement 2.2)
        mask = cv2.inRange(hsv_frame, self.hsv_lower, self.hsv_upper)
        
        # Step 3: Morphological operations - Erosion to remove noise (Requirement 2.3)
        mask = cv2.erode(mask, self.morph_kernel, iterations=2)
        
        # Step 4: Morphological operations - Dilation to restore ball size (Requirement 2.3)
        mask = cv2.dilate(mask, self.morph_kernel, iterations=2)
        
        # Step 5: Find contours (Requirement 2.4)
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Step 6: Filter contours by minimum area (Requirement 2.5)
        valid_contours = [
            c for c in contours
            if cv2.contourArea(c) >= self.min_contour_area
        ]
        
        # Step 7: Select largest contour as ball candidate (Requirement 2.5)
        if not valid_contours:
            # No valid contour found (Requirement 2.7)
            processing_time = (time.perf_counter() - start_time) * 1000
            return DetectionResult(
                centroid=None,
                contour_area=0.0,
                processing_time_ms=processing_time
            )
        
        largest_contour = max(valid_contours, key=cv2.contourArea)
        contour_area = cv2.contourArea(largest_contour)
        
        # Step 8: Calculate centroid using cv2.moments (Requirement 2.6)
        M = cv2.moments(largest_contour)
        
        # Check if moment is valid (avoid division by zero)
        if M["m00"] == 0:
            # Invalid contour (Requirement 2.7)
            processing_time = (time.perf_counter() - start_time) * 1000
            return DetectionResult(
                centroid=None,
                contour_area=contour_area,
                processing_time_ms=processing_time
            )
        
        # Calculate centroid coordinates
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
        
        # Calculate processing time
        processing_time = (time.perf_counter() - start_time) * 1000
        
        return DetectionResult(
            centroid=(cx, cy),
            contour_area=contour_area,
            processing_time_ms=processing_time
        )
    
    def update_hsv_range(
        self,
        hsv_lower: np.ndarray,
        hsv_upper: np.ndarray
    ) -> None:
        """Update HSV color range thresholds for runtime calibration.
        
        This method allows dynamic adjustment of color detection parameters
        without recreating the DetectionModule instance (Requirement 2.2).
        
        Args:
            hsv_lower: New lower HSV bound [H, S, V]
            hsv_upper: New upper HSV bound [H, S, V]
        """
        self.hsv_lower = np.array(hsv_lower, dtype=np.uint8)
        self.hsv_upper = np.array(hsv_upper, dtype=np.uint8)
