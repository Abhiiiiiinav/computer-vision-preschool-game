"""
Unit tests for CalibrationModule
Tests homography computation and coordinate transformation.
"""

import pytest
import numpy as np
from src.calibration.calibration_module import CalibrationModule


class TestCalibrationModule:
    """Test suite for CalibrationModule."""
    
    def test_initialization(self):
        """Test CalibrationModule initializes in uncalibrated state."""
        cal = CalibrationModule()
        assert not cal.is_calibrated()
        assert cal.get_homography() is None
    
    def test_calibrate_with_valid_points(self):
        """Test calibration with 4 valid point correspondences."""
        cal = CalibrationModule()
        
        # Define 4 corner correspondences (camera -> surface)
        camera_points = [(100, 100), (500, 100), (500, 400), (100, 400)]
        surface_points = [(0, 0), (800, 0), (800, 600), (0, 600)]
        
        success = cal.calibrate(camera_points, surface_points)
        
        assert success
        assert cal.is_calibrated()
        assert cal.get_homography() is not None
        assert cal.get_homography().shape == (3, 3)
    
    def test_calibrate_with_insufficient_points(self):
        """Test calibration fails with less than 4 points."""
        cal = CalibrationModule()
        
        camera_points = [(100, 100), (500, 100)]
        surface_points = [(0, 0), (800, 0)]
        
        success = cal.calibrate(camera_points, surface_points)
        
        assert not success
        assert not cal.is_calibrated()
    
    def test_calibrate_with_mismatched_lengths(self):
        """Test calibration fails when point lists have different lengths."""
        cal = CalibrationModule()
        
        camera_points = [(100, 100), (500, 100), (500, 400), (100, 400)]
        surface_points = [(0, 0), (800, 0)]
        
        success = cal.calibrate(camera_points, surface_points)
        
        assert not success
        assert not cal.is_calibrated()
    
    def test_transform_point_after_calibration(self):
        """Test point transformation produces reasonable results."""
        cal = CalibrationModule()
        
        # Simple identity-like mapping
        camera_points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        surface_points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        
        cal.calibrate(camera_points, surface_points)
        
        # Transform center point
        result = cal.transform_point((50, 50))
        
        # Should be close to (50, 50) for identity mapping
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert abs(result[0] - 50) < 5  # Allow small error
        assert abs(result[1] - 50) < 5
    
    def test_transform_point_without_calibration(self):
        """Test transform_point raises error when not calibrated."""
        cal = CalibrationModule()
        
        with pytest.raises(RuntimeError, match="Calibration required"):
            cal.transform_point((100, 100))
    
    def test_load_homography(self):
        """Test loading pre-computed homography matrix."""
        cal = CalibrationModule()
        
        # Create a simple identity-like homography
        H = np.array([
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0]
        ], dtype=np.float64)
        
        cal.load_homography(H)
        
        assert cal.is_calibrated()
        loaded_H = cal.get_homography()
        assert loaded_H is not None
        np.testing.assert_array_almost_equal(loaded_H, H)
    
    def test_load_invalid_homography(self):
        """Test loading invalid homography matrix raises error."""
        cal = CalibrationModule()
        
        # Wrong shape matrix
        invalid_H = np.array([[1, 0], [0, 1]])
        
        with pytest.raises(ValueError, match="must be 3x3"):
            cal.load_homography(invalid_H)
    
    def test_load_none_homography(self):
        """Test loading None clears calibration."""
        cal = CalibrationModule()
        
        # First calibrate
        camera_points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        surface_points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        cal.calibrate(camera_points, surface_points)
        
        assert cal.is_calibrated()
        
        # Load None
        cal.load_homography(None)
        
        assert not cal.is_calibrated()
        assert cal.get_homography() is None
    
    def test_get_homography_returns_copy(self):
        """Test get_homography returns a copy, not reference."""
        cal = CalibrationModule()
        
        camera_points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        surface_points = [(0, 0), (100, 0), (100, 100), (0, 100)]
        cal.calibrate(camera_points, surface_points)
        
        H1 = cal.get_homography()
        H2 = cal.get_homography()
        
        # Should be equal but not the same object
        np.testing.assert_array_equal(H1, H2)
        assert H1 is not H2
    
    def test_transform_corner_points(self):
        """Test transformation of corner points matches calibration."""
        cal = CalibrationModule()
        
        # Define corner mapping
        camera_points = [(100, 100), (500, 100), (500, 400), (100, 400)]
        surface_points = [(0, 0), (800, 0), (800, 600), (0, 600)]
        
        cal.calibrate(camera_points, surface_points)
        
        # Transform first corner
        result = cal.transform_point((100, 100))
        
        # Should be close to (0, 0)
        assert abs(result[0] - 0) < 5
        assert abs(result[1] - 0) < 5
    
    def test_performance_requirement(self):
        """Test transformation completes within 2ms (Requirement 5.7)."""
        import time
        
        cal = CalibrationModule()
        
        camera_points = [(0, 0), (640, 0), (640, 480), (0, 480)]
        surface_points = [(0, 0), (1920, 0), (1920, 1080), (0, 1080)]
        cal.calibrate(camera_points, surface_points)
        
        # Measure transformation time
        start = time.perf_counter()
        for _ in range(100):
            cal.transform_point((320, 240))
        end = time.perf_counter()
        
        avg_time_ms = ((end - start) / 100) * 1000
        
        # Should be well under 2ms
        assert avg_time_ms < 2.0, f"Average time {avg_time_ms:.3f}ms exceeds 2ms requirement"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
