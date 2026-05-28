"""
Launcher Module Integration Tests
==================================
Tests that modules integrate correctly with the main launcher.
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


class TestLauncherModuleIntegration:
    """Test module integration with launcher."""
    
    @patch('modules.grab_sort.grab_sort_hybrid.pygame')
    def test_grab_sort_launch_from_launcher(self, mock_pygame):
        """Test Grab & Sort can be launched from launcher."""
        # Mock pygame
        mock_pygame.init = Mock()
        mock_pygame.display.set_mode = Mock(return_value=Mock())
        mock_pygame.quit = Mock()
        
        # Import the hybrid version used by launcher
        from modules.grab_sort.grab_sort_hybrid import run
        
        # Should be callable
        assert callable(run)

    
    def test_whos_that_launch_from_launcher(self):
        """Test Who's That? can be launched from launcher."""
        from modules.whos_that.whos_that_game import run
        
        assert callable(run)
    
    def test_pose_matching_launch_from_launcher(self):
        """Test Pose Matching can be launched from launcher."""
        from modules.pose_matching.pose_game import run
        
        assert callable(run)
    
    def test_all_modules_have_run_function(self):
        """Test all three modules have run() entry point."""
        modules = [
            "modules.grab_sort.grab_sort_game",
            "modules.whos_that.whos_that_game",
            "modules.pose_matching.pose_game"
        ]
        
        for module_path in modules:
            module = __import__(module_path, fromlist=['run'])
            assert hasattr(module, 'run'), f"{module_path} must have run() function"
            assert callable(module.run), f"{module_path}.run() must be callable"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
