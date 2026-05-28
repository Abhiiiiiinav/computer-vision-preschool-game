"""
Unit Tests — CalibrationManager
=================================
Tests homography computation, coordinate transformation, and save/load.
"""
import sys
import os
import pytest
import tempfile
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from calibration.calibration_manager import CalibrationManager


class TestHomographyComputation:
    """Homography matrix computation."""

    def setup_method(self):
        self.cal = CalibrationManager(save_dir=tempfile.mkdtemp())

    def test_compute_with_identity_mapping(self):
        """Same source and destination should produce near-identity matrix."""
        points = [(0, 0), (800, 0), (800, 600), (0, 600)]
        success = self.cal.set_manual_points(points, points)
        assert success is True
        assert self.cal.is_calibrated() is True

    def test_compute_with_scaled_mapping(self):
        """Scaling transformation."""
        src = [(0, 0), (640, 0), (640, 480), (0, 480)]
        dst = [(0, 0), (800, 0), (800, 600), (0, 600)]
        success = self.cal.set_manual_points(src, dst)
        assert success is True

    def test_compute_needs_four_points(self):
        """Less than 4 points should fail."""
        src = [(0, 0), (100, 0), (100, 100)]
        dst = [(0, 0), (200, 0), (200, 200)]
        success = self.cal.set_manual_points(src, dst)
        assert success is False

    def test_reprojection_error_for_identity(self):
        """Identity mapping should have zero error."""
        points = [(0, 0), (800, 0), (800, 600), (0, 600)]
        self.cal.set_manual_points(points, points)
        error = self.cal.get_reprojection_error()
        assert error < 1.0  # Should be near zero


class TestCoordinateTransform:
    """Coordinate transformation."""

    def setup_method(self):
        self.cal = CalibrationManager(save_dir=tempfile.mkdtemp())
        # Simple 2x scale mapping
        src = [(0, 0), (400, 0), (400, 300), (0, 300)]
        dst = [(0, 0), (800, 0), (800, 600), (0, 600)]
        self.cal.set_manual_points(src, dst)

    def test_transform_origin(self):
        result = self.cal.transform_point(0, 0)
        assert result is not None
        px, py = result
        assert abs(px - 0) < 2
        assert abs(py - 0) < 2

    def test_transform_center(self):
        result = self.cal.transform_point(200, 150)
        assert result is not None
        px, py = result
        # Should be approximately (400, 300) with 2x scaling
        assert abs(px - 400) < 5
        assert abs(py - 300) < 5

    def test_transform_without_calibration(self):
        uncal = CalibrationManager(save_dir=tempfile.mkdtemp())
        result = uncal.transform_point(100, 100)
        assert result is None

    def test_transform_multiple_points(self):
        points = [(0, 0), (200, 150), (400, 300)]
        results = self.cal.transform_points(points)
        assert len(results) == 3

    def test_inverse_transform(self):
        """Transform and inverse should round-trip."""
        result = self.cal.transform_point(100, 75)
        assert result is not None
        inverse = self.cal.inverse_transform_point(*result)
        assert inverse is not None
        assert abs(inverse[0] - 100) < 2
        assert abs(inverse[1] - 75) < 2


class TestSaveLoad:
    """Save and load calibration data."""

    def test_save_and_load(self):
        tmpdir = tempfile.mkdtemp()
        cal1 = CalibrationManager(save_dir=tmpdir)
        src = [(0, 0), (640, 0), (640, 480), (0, 480)]
        dst = [(0, 0), (800, 0), (800, 600), (0, 600)]
        cal1.set_manual_points(src, dst)
        cal1.save()

        # Load into new instance
        cal2 = CalibrationManager(save_dir=tmpdir)
        loaded = cal2.load()
        assert loaded is True
        assert cal2.is_calibrated() is True

        # Should produce same transform
        r1 = cal1.transform_point(320, 240)
        r2 = cal2.transform_point(320, 240)
        assert r1 is not None and r2 is not None
        assert abs(r1[0] - r2[0]) < 0.01
        assert abs(r1[1] - r2[1]) < 0.01

    def test_load_nonexistent(self):
        cal = CalibrationManager(save_dir=tempfile.mkdtemp())
        loaded = cal.load()
        assert loaded is False


class TestProperties:
    """Property accessors."""

    def test_get_homography(self):
        cal = CalibrationManager(save_dir=tempfile.mkdtemp())
        src = [(0, 0), (640, 0), (640, 480), (0, 480)]
        dst = [(0, 0), (800, 0), (800, 600), (0, 600)]
        cal.set_manual_points(src, dst)

        H = cal.get_homography()
        assert H is not None
        assert H.shape == (3, 3)

    def test_get_reference_points(self):
        cal = CalibrationManager(save_dir=tempfile.mkdtemp())
        src = [(0, 0), (640, 0), (640, 480), (0, 480)]
        dst = [(0, 0), (800, 0), (800, 600), (0, 600)]
        cal.set_manual_points(src, dst)

        refs = cal.get_reference_points()
        assert len(refs["camera"]) == 4
        assert len(refs["projection"]) == 4

    def test_draw_overlay_no_crash(self):
        """Drawing overlay shouldn't crash."""
        import cv2
        cal = CalibrationManager(save_dir=tempfile.mkdtemp())
        src = [(100, 100), (540, 100), (540, 380), (100, 380)]
        dst = [(0, 0), (800, 0), (800, 600), (0, 600)]
        cal.set_manual_points(src, dst)

        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        result = cal.draw_calibration_overlay(frame)
        assert result.shape == (480, 640, 3)
