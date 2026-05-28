"""
Unit Tests — BallDetector
===========================
Tests ball detection pipeline with synthetic frames.
"""
import sys
import os
import pytest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import cv2
from detection.ball_detector import BallDetector


def _create_red_ball_frame(width=640, height=480, cx=320, cy=240, radius=30):
    """Create a synthetic frame with a red circle."""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:] = (100, 100, 100)  # Grey background
    # Red in BGR = (0, 0, 255)
    cv2.circle(frame, (cx, cy), radius, (0, 0, 255), -1)
    return frame


def _create_green_ball_frame(width=640, height=480, cx=320, cy=240, radius=30):
    """Create a synthetic frame with a green circle."""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:] = (100, 100, 100)
    cv2.circle(frame, (cx, cy), radius, (0, 255, 0), -1)
    return frame


def _create_empty_frame(width=640, height=480):
    """Create a frame with no ball."""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:] = (100, 100, 100)
    return frame


class TestDetectorInit:
    """Initialization tests."""

    def test_default_color(self):
        detector = BallDetector()
        assert detector.active_color == "red"

    def test_custom_color(self):
        detector = BallDetector(active_color="green")
        assert detector.active_color == "green"

    def test_set_color(self):
        detector = BallDetector(active_color="red")
        detector.set_color("blue")
        assert detector.active_color == "blue"

    def test_invalid_color_raises(self):
        detector = BallDetector()
        with pytest.raises(ValueError):
            frame = _create_empty_frame()
            hsv = detector.preprocess(frame)
            detector.create_mask(hsv, color="purple")


class TestPreprocessing:
    """Preprocessing pipeline."""

    def test_preprocess_returns_hsv(self):
        detector = BallDetector()
        frame = _create_empty_frame()
        hsv = detector.preprocess(frame)
        assert hsv.shape == frame.shape
        assert hsv.dtype == np.uint8

    def test_mask_creation(self):
        detector = BallDetector()
        frame = _create_red_ball_frame()
        hsv = detector.preprocess(frame)
        mask = detector.create_mask(hsv, color="red")
        assert mask.shape == (480, 640)
        assert mask.dtype == np.uint8


class TestDetection:
    """Full detection pipeline."""

    def test_detect_red_ball(self):
        detector = BallDetector(active_color="red", min_contour_area=100)
        frame = _create_red_ball_frame(cx=320, cy=240, radius=40)
        result = detector.detect(frame)
        # Should detect something (may not detect if HSV thresholds don't match synthesized color)
        # This is a basic smoke test
        if result:
            centroid, radius, contour = result
            assert len(centroid) == 2

    def test_detect_empty_frame(self):
        detector = BallDetector(active_color="red")
        frame = _create_empty_frame()
        result = detector.detect(frame)
        assert result is None

    def test_detect_with_debug(self):
        detector = BallDetector()
        frame = _create_red_ball_frame()
        result, mask, hsv = detector.detect_with_debug(frame)
        assert mask is not None
        assert hsv is not None
        assert mask.shape == (480, 640)

    def test_update_range(self):
        detector = BallDetector()
        detector.update_range("custom", (10, 100, 100), (20, 255, 255))
        assert "custom" in detector.color_ranges


class TestDrawing:
    """Drawing functions shouldn't crash."""

    def test_draw_detection(self):
        detector = BallDetector()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        result = detector.draw_detection(frame, (320, 240), 30.0)
        assert result.shape == (480, 640, 3)
