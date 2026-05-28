"""Configuration management for the Enhanced Ball Tracking System."""

import json
import os
from typing import Any, Dict, Optional


class ConfigurationManager:
    """Manages loading, saving, and accessing system configuration parameters."""
    
    DEFAULT_CONFIG = {
        "camera": {
            "index": 0,
            "resolution": [640, 480],
            "fps": 30
        },
        "detection": {
            "hsv_lower": [20, 100, 100],
            "hsv_upper": [30, 255, 255],
            "min_contour_area": 100
        },
        "tracking": {
            "history_size": 30,
            "smoothing_window": 5
        },
        "impact": {
            "velocity_threshold": 5.0,
            "confirmation_frames": 15,
            "position_tolerance": 10.0,
            "debounce_seconds": 2.0
        },
        "calibration": {
            "homography_matrix": None,
            "surface_width": 1920,
            "surface_height": 1080
        },
        "grid": {
            "margin": 0.0
        },
        "performance": {
            "max_latency_ms": 50,
            "cpu_warning_threshold": 0.8
        },
        "debug": {
            "enabled": False,
            "show_trajectory": True,
            "show_grid": True,
            "show_fps": True
        }
    }
    
    def __init__(self, config_path: str = "config/ball_tracker_config.json"):
        """Initialize configuration manager.
        
        Args:
            config_path: Path to the configuration file
        """
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        
    def load(self) -> Dict[str, Any]:
        """Load configuration from file.
        
        If the file is missing or corrupted, creates a default configuration.
        
        Returns:
            The loaded configuration dictionary
        """
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    self.config = json.load(f)
            else:
                # Create default config if file doesn't exist
                self.config = self.DEFAULT_CONFIG.copy()
                self._ensure_config_directory()
                self.save(self.config)
        except (json.JSONDecodeError, IOError) as e:
            # If file is corrupted, create default config
            print(f"Warning: Failed to load config from {self.config_path}: {e}")
            print("Creating default configuration...")
            self.config = self.DEFAULT_CONFIG.copy()
            self._ensure_config_directory()
            self.save(self.config)
        
        return self.config
    
    def save(self, config: Dict[str, Any]) -> None:
        """Save configuration to file.
        
        Args:
            config: Configuration dictionary to save
        """
        self._ensure_config_directory()
        self.config = config
        
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
        except IOError as e:
            print(f"Error: Failed to save config to {self.config_path}: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation.
        
        Args:
            key: Configuration key (supports nested keys with dots, e.g., "camera.fps")
            default: Default value if key is not found
            
        Returns:
            The configuration value or default if not found
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Set a configuration value using dot notation.
        
        Args:
            key: Configuration key (supports nested keys with dots, e.g., "camera.fps")
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        # Navigate to the parent dictionary
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
    
    def _ensure_config_directory(self) -> None:
        """Ensure the configuration directory exists."""
        config_dir = os.path.dirname(self.config_path)
        if config_dir and not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)
