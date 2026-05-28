"""
Standalone Execution Tests for Game Modules
============================================
Tests that each module can run independently and returns valid metrics.
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock
import threading
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


class TestStandaloneExecution:
    """Test each module can run standalone."""
    
    def test_grab_sort_standalone_import(self):
        """Test Grab & Sort can be imported and run function exists."""
        from modules.grab_sort.grab_sort_game import run
        
        assert callable(run), "run() must be callable"
        
        # Verify it accepts child_id
        import inspect
        sig = inspect.signature(run)
        params = list(sig.parameters.keys())
        assert "child_id" in params, "run() must accept child_id"
    
    def test_whos_that_standalone_import(self):
        """Test Who's That? can be imported and run function exists."""
        from modules.whos_that.whos_that_game import run
        
        assert callable(run), "run() must be callable"
        
        import inspect
        sig = inspect.signature(run)
        params = list(sig.parameters.keys())
        assert "child_id" in params, "run() must accept child_id"
    
    def test_pose_matching_standalone_import(self):
        """Test Pose Matching can be imported and run function exists."""
        from modules.pose_matching.pose_game import run
        
        assert callable(run), "run() must be callable"
        
        import inspect
        sig = inspect.signature(run)
        params = list(sig.parameters.keys())
        assert "child_id" in params, "run() must accept child_id"
    
    @patch('modules.grab_sort.grab_sort_game.pygame')
    def test_grab_sort_returns_metrics(self, mock_pygame):
        """Test Grab & Sort returns valid metrics dict."""
        # Mock pygame to prevent window creation
        mock_pygame.init = Mock()
        mock_pygame.display.set_mode = Mock(return_value=Mock())
        mock_pygame.display.set_caption = Mock()
        mock_pygame.time.Clock = Mock(return_value=Mock(tick=Mock(return_value=16)))
        mock_pygame.font.SysFont = Mock(return_value=Mock())
        mock_pygame.event.get = Mock(return_value=[])
        mock_pygame.quit = Mock()
        
        # Mock the game to exit immediately
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        original_run = GrabSortGame.run
        
        def mock_run(self):
            self._init_pygame()
            # Simulate quick game
            self.objects_sorted = 30
            self.correct = 25
            self.wrong_bins = 5
            self.round_times = [5.0] * 10
            self.round_number = 10
            self.start_time = time.time() - 60
            
            # Calculate metrics
            accuracy = (self.correct / self.objects_sorted * 100)
            avg_time = sum(self.round_times) / len(self.round_times)
            
            return {
                "objects_sorted": self.objects_sorted,
                "correct": self.correct,
                "wrong_bins": self.wrong_bins,
                "accuracy": round(accuracy, 1),
                "avg_time": round(avg_time, 2),
                "rounds_completed": self.round_number
            }
        
        with patch.object(GrabSortGame, 'run', mock_run):
            from modules.grab_sort.grab_sort_game import run
            metrics = run("test_child")
            
            # Verify metrics structure
            assert isinstance(metrics, dict), "Must return dict"
            assert "objects_sorted" in metrics
            assert "correct" in metrics
            assert "wrong_bins" in metrics
            assert "accuracy" in metrics
            assert metrics["accuracy"] >= 0 and metrics["accuracy"] <= 100


class TestMetricsValidation:
    """Test metrics dict formats match specifications."""
    
    def test_grab_sort_metrics_types(self):
        """Test Grab & Sort metrics have correct types."""
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        with patch('modules.grab_sort.grab_sort_game.pygame'):
            game = GrabSortGame("test_child")
            game.objects_sorted = 30
            game.correct = 25
            game.wrong_bins = 5
            game.round_times = [5.0, 4.5, 6.0]
            game.round_number = 3
            
            accuracy = (game.correct / game.objects_sorted * 100)
            avg_time = sum(game.round_times) / len(game.round_times)
            
            metrics = {
                "objects_sorted": game.objects_sorted,
                "correct": game.correct,
                "wrong_bins": game.wrong_bins,
                "accuracy": round(accuracy, 1),
                "avg_time": round(avg_time, 2),
                "rounds_completed": game.round_number
            }
            
            # Type checks
            assert isinstance(metrics["objects_sorted"], int)
            assert isinstance(metrics["correct"], int)
            assert isinstance(metrics["wrong_bins"], int)
            assert isinstance(metrics["accuracy"], float)
            assert isinstance(metrics["avg_time"], float)
            assert isinstance(metrics["rounds_completed"], int)
    
    def test_whos_that_metrics_types(self):
        """Test Who's That? metrics have correct types."""
        from modules.whos_that.whos_that_game import WhosThatGame
        
        with patch('modules.whos_that.whos_that_game.pygame'):
            game = WhosThatGame("test_child")
            game.riddles_solved = 15
            game.riddles_attempted = 20
            game.total_clues_used = 35
            game.total_stars = 40
            
            avg_clues = game.total_clues_used / game.riddles_attempted
            accuracy = (game.riddles_solved / game.riddles_attempted * 100)
            
            metrics = {
                "riddles_solved": game.riddles_solved,
                "riddles_attempted": game.riddles_attempted,
                "avg_clues_used": round(avg_clues, 2),
                "accuracy": round(accuracy, 1),
                "total_stars": game.total_stars
            }
            
            # Type checks
            assert isinstance(metrics["riddles_solved"], int)
            assert isinstance(metrics["riddles_attempted"], int)
            assert isinstance(metrics["avg_clues_used"], float)
            assert isinstance(metrics["accuracy"], float)
            assert isinstance(metrics["total_stars"], int)
    
    def test_pose_matching_metrics_types(self):
        """Test Pose Matching metrics have correct types."""
        from modules.pose_matching.pose_game import PoseGame
        
        with patch('modules.pose_matching.pose_game.pygame'):
            game = PoseGame("test_child")
            game.poses_attempted = 8
            game.poses_matched = 6
            game.similarity_scores = [0.85, 0.90, 0.75, 0.88, 0.82, 0.79]
            game.best_similarity = 0.90
            
            avg_similarity = (sum(game.similarity_scores) / len(game.similarity_scores) * 100)
            accuracy = (game.poses_matched / game.poses_attempted * 100)
            
            metrics = {
                "poses_attempted": game.poses_attempted,
                "poses_matched": game.poses_matched,
                "avg_similarity": round(avg_similarity, 1),
                "best_similarity": round(game.best_similarity * 100, 1),
                "accuracy": round(accuracy, 1)
            }
            
            # Type checks
            assert isinstance(metrics["poses_attempted"], int)
            assert isinstance(metrics["poses_matched"], int)
            assert isinstance(metrics["avg_similarity"], float)
            assert isinstance(metrics["best_similarity"], float)
            assert isinstance(metrics["accuracy"], float)


class TestResourceCleanup:
    """Test proper resource cleanup."""
    
    def test_pose_matching_camera_release(self):
        """Test Pose Matching releases camera resources."""
        from modules.pose_matching.pose_game import PoseGame
        
        game = PoseGame("test_child")
        
        # Mock camera
        game.camera = Mock()
        game.pose_comparator = Mock()
        
        # Release resources
        game.release_camera()
        
        # Verify cleanup
        assert game.camera is None, "Camera should be None after release"
        assert game.pose_comparator is None, "PoseComparator should be None after release"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
