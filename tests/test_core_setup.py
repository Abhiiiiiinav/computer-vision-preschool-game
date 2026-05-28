"""Tests for core project setup: models and configuration manager."""

import pytest
import os
import json
import tempfile
from src.models import (
    Position, ImpactEvent, DetectionResult, SystemState,
    ImpactState, CameraState
)
from src.config_manager import ConfigurationManager


class TestModels:
    """Test core data models."""
    
    def test_impact_event_creation(self):
        """Test ImpactEvent dataclass creation."""
        event = ImpactEvent(
            grid_index=4,
            timestamp=1234567890.123,
            camera_position=(320.5, 240.5),
            surface_position=(960.0, 540.0)
        )
        assert event.grid_index == 4
        assert event.timestamp == 1234567890.123
        assert event.camera_position == (320.5, 240.5)
        assert event.surface_position == (960.0, 540.0)
    
    def test_detection_result_creation(self):
        """Test DetectionResult dataclass creation."""
        result = DetectionResult(
            centroid=(100.0, 200.0),
            contour_area=500.0,
            processing_time_ms=12.5
        )
        assert result.centroid == (100.0, 200.0)
        assert result.contour_area == 500.0
        assert result.processing_time_ms == 12.5
    
    def test_detection_result_with_none_centroid(self):
        """Test DetectionResult with None centroid."""
        result = DetectionResult(
            centroid=None,
            contour_area=0.0,
            processing_time_ms=10.0
        )
        assert result.centroid is None
    
    def test_system_state_creation(self):
        """Test SystemState dataclass creation."""
        state = SystemState(
            is_running=True,
            fps=30.5,
            frame_count=1000,
            detection_rate=0.95,
            last_error=None,
            impact_count=5
        )
        assert state.is_running is True
        assert state.fps == 30.5
        assert state.frame_count == 1000
        assert state.detection_rate == 0.95
        assert state.last_error is None
        assert state.impact_count == 5
    
    def test_impact_state_enum(self):
        """Test ImpactState enum values."""
        assert ImpactState.IDLE.value == "idle"
        assert ImpactState.MONITORING.value == "monitoring"
        assert ImpactState.DEBOUNCE.value == "debounce"
    
    def test_camera_state_enum(self):
        """Test CameraState enum values."""
        assert CameraState.UNINITIALIZED.value == "uninitialized"
        assert CameraState.RUNNING.value == "running"
        assert CameraState.ERROR.value == "error"
        assert CameraState.RECONNECTING.value == "reconnecting"


class TestConfigurationManager:
    """Test configuration manager."""
    
    def test_load_creates_default_config_if_missing(self):
        """Test that load() creates default config when file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "config", "test_config.json")
            manager = ConfigurationManager(config_path)
            
            config = manager.load()
            
            assert config is not None
            assert "camera" in config
            assert "detection" in config
            assert "tracking" in config
            assert os.path.exists(config_path)
    
    def test_save_and_load_config(self):
        """Test saving and loading configuration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "test_config.json")
            manager = ConfigurationManager(config_path)
            
            test_config = {
                "camera": {"index": 1, "fps": 60},
                "detection": {"hsv_lower": [10, 50, 50]}
            }
            
            manager.save(test_config)
            loaded_config = manager.load()
            
            assert loaded_config["camera"]["index"] == 1
            assert loaded_config["camera"]["fps"] == 60
            assert loaded_config["detection"]["hsv_lower"] == [10, 50, 50]
    
    def test_get_nested_value(self):
        """Test getting nested configuration values."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "test_config.json")
            manager = ConfigurationManager(config_path)
            manager.load()
            
            fps = manager.get("camera.fps")
            assert fps == 30
            
            hsv_lower = manager.get("detection.hsv_lower")
            assert hsv_lower == [20, 100, 100]
    
    def test_get_with_default(self):
        """Test getting value with default fallback."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "test_config.json")
            manager = ConfigurationManager(config_path)
            manager.load()
            
            value = manager.get("nonexistent.key", default=42)
            assert value == 42
    
    def test_set_nested_value(self):
        """Test setting nested configuration values."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "test_config.json")
            manager = ConfigurationManager(config_path)
            manager.load()
            
            manager.set("camera.fps", 60)
            assert manager.get("camera.fps") == 60
            
            manager.set("new_section.new_key", "test_value")
            assert manager.get("new_section.new_key") == "test_value"
    
    def test_load_corrupted_config_creates_default(self):
        """Test that corrupted config file triggers default creation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, "test_config.json")
            
            # Create corrupted JSON file
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            with open(config_path, 'w') as f:
                f.write("{invalid json content")
            
            manager = ConfigurationManager(config_path)
            config = manager.load()
            
            # Should have loaded default config
            assert "camera" in config
            assert "detection" in config
