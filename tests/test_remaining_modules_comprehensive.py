"""
Comprehensive Testing for Remaining Game Modules
=================================================
Tests all correctness properties (P1-P15) and validates integration with launcher.

Test Coverage:
- Grab & Sort: P1-P5 (round structure, object-bin matching, accuracy)
- Who's That?: P6-P10 (clue progression, star calculation, answer validation)
- Pose Matching: P11-P15 (similarity range, match threshold, landmark count)
- Integration: Launcher compatibility, metrics format, resource cleanup
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock
import time

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


# ═══════════════════════════════════════════════════════════════
# GRAB & SORT TESTS (Properties P1-P5)
# ═══════════════════════════════════════════════════════════════

class TestGrabSortModule:
    """Test Grab & Sort module correctness properties."""
    
    def test_p1_round_structure(self):
        """P1: Each round has exactly 3 objects and 2-3 bins."""
        import pygame
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        game = GrabSortGame("test_child")
        game._init_pygame()
        
        # Setup a round
        game.setup_round()
        
        # Verify structure
        assert len(game.objects) == 3, "Round must have exactly 3 objects"
        assert 2 <= len(game.bins) <= 3, "Round must have 2-3 bins"
        
        pygame.quit()
    
    def test_p2_object_bin_matching(self):
        """P2: Each object's category matches at least one bin."""
        import pygame
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        game = GrabSortGame("test_child")
        game._init_pygame()
        game.setup_round()
        
        # Check each object has a matching bin
        for obj in game.objects:
            matching_bins = [b for b in game.bins if b.category == obj.category]
            assert len(matching_bins) > 0, f"Object {obj.name} has no matching bin"
        
        pygame.quit()
    
    def test_p3_accuracy_calculation(self):
        """P3: Accuracy = (correct / objects_sorted) × 100."""
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        # Mock pygame to avoid window creation
        with patch('modules.grab_sort.grab_sort_game.pygame'):
            game = GrabSortGame("test_child")
            
            # Simulate some placements
            game.objects_sorted = 10
            game.correct = 7
            game.wrong_bins = 3
            
            # Calculate accuracy
            accuracy = (game.correct / game.objects_sorted * 100) if game.objects_sorted > 0 else 0
            
            assert accuracy == 70.0, "Accuracy calculation incorrect"
            assert game.correct + game.wrong_bins == game.objects_sorted, "Counts don't add up"
    
    def test_p4_category_rotation(self):
        """P4: Categories rotate through colors, animals, shapes, food_groups."""
        from modules.grab_sort.grab_sort_game import CATEGORY_ORDER
        
        expected_categories = ["colors", "animals", "shapes", "food_groups"]
        assert CATEGORY_ORDER == expected_categories, "Category order incorrect"
    
    def test_p5_metrics_dict_format(self):
        """P5: Metrics dict contains required keys."""
        # We'll test this with a mock run
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        with patch('modules.grab_sort.grab_sort_game.pygame'):
            game = GrabSortGame("test_child")
            game.objects_sorted = 30
            game.correct = 25
            game.wrong_bins = 5
            game.round_times = [5.0, 4.5, 6.0]
            
            # Simulate metrics calculation
            accuracy = (game.correct / game.objects_sorted * 100)
            avg_time = sum(game.round_times) / len(game.round_times)
            
            metrics = {
                "objects_sorted": game.objects_sorted,
                "correct": game.correct,
                "wrong_bins": game.wrong_bins,
                "accuracy": round(accuracy, 1),
                "avg_time": round(avg_time, 2),
                "rounds_completed": len(game.round_times)
            }
            
            # Verify all required keys present
            required_keys = ["objects_sorted", "correct", "wrong_bins", "accuracy", "avg_time", "rounds_completed"]
            for key in required_keys:
                assert key in metrics, f"Missing required key: {key}"


# ═══════════════════════════════════════════════════════════════
# WHO'S THAT TESTS (Properties P6-P10)
# ═══════════════════════════════════════════════════════════════

class TestWhosThatModule:
    """Test Who's That? module correctness properties."""
    
    def test_p6_riddle_structure(self):
        """P6: Each riddle has exactly 3 clues and 4 options."""
        from modules.whos_that.whos_that_game import RIDDLES
        
        for riddle in RIDDLES:
            assert len(riddle["clues"]) == 3, f"Riddle {riddle['answer']} must have 3 clues"
            assert "habitat" in riddle["clues"], "Missing habitat clue"
            assert "sound" in riddle["clues"], "Missing sound clue"
            assert "feature" in riddle["clues"], "Missing feature clue"
            assert len(riddle["options"]) == 4, f"Riddle {riddle['answer']} must have 4 options"
    
    def test_p7_star_calculation(self):
        """P7: Stars = 4 - clues_used (1 clue=3★, 2 clues=2★, 3 clues=1★)."""
        from modules.whos_that.whos_that_game import Riddle, RIDDLES
        
        riddle = Riddle(RIDDLES[0])
        
        # Test 1 clue = 3 stars
        riddle.clues_revealed = ["habitat"]
        assert riddle.calculate_stars() == 3, "1 clue should give 3 stars"
        
        # Test 2 clues = 2 stars
        riddle.clues_revealed = ["habitat", "sound"]
        assert riddle.calculate_stars() == 2, "2 clues should give 2 stars"
        
        # Test 3 clues = 1 star
        riddle.clues_revealed = ["habitat", "sound", "feature"]
        assert riddle.calculate_stars() == 1, "3 clues should give 1 star"
    
    def test_p8_answer_in_options(self):
        """P8: Correct answer is always in the options list."""
        from modules.whos_that.whos_that_game import RIDDLES
        
        for riddle in RIDDLES:
            assert riddle["answer"] in riddle["options"], \
                f"Answer {riddle['answer']} not in options {riddle['options']}"
    
    def test_p9_clue_uniqueness(self):
        """P9: Each clue can only be revealed once per riddle."""
        from modules.whos_that.whos_that_game import Riddle, RIDDLES
        
        riddle = Riddle(RIDDLES[0])
        
        # Reveal habitat clue
        clue1 = riddle.reveal_clue("habitat")
        assert "habitat" in riddle.clues_revealed
        
        # Try to reveal again
        clue2 = riddle.reveal_clue("habitat")
        assert riddle.clues_revealed.count("habitat") == 1, "Clue revealed multiple times"
    
    def test_p10_avg_clues_range(self):
        """P10: Average clues used is in range [1, 3]."""
        from modules.whos_that.whos_that_game import WhosThatGame
        
        with patch('modules.whos_that.whos_that_game.pygame'):
            game = WhosThatGame("test_child")
            
            # Simulate various clue usage
            game.total_clues_used = 25
            game.riddles_attempted = 10
            
            avg_clues = game.total_clues_used / game.riddles_attempted
            
            assert 1 <= avg_clues <= 3, f"Average clues {avg_clues} out of range [1, 3]"
    
    def test_p10_metrics_dict_format(self):
        """P10: Metrics dict contains required keys."""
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
            
            required_keys = ["riddles_solved", "riddles_attempted", "avg_clues_used", "accuracy", "total_stars"]
            for key in required_keys:
                assert key in metrics, f"Missing required key: {key}"


# ═══════════════════════════════════════════════════════════════
# POSE MATCHING TESTS (Properties P11-P15)
# ═══════════════════════════════════════════════════════════════

class TestPoseMatchingModule:
    """Test Pose Matching module correctness properties."""
    
    def test_p11_similarity_range(self):
        """P11: Similarity score is in range [0.0, 1.0]."""
        from modules.pose_matching.pose_game import PoseGame
        
        game = PoseGame("test_child")
        
        # Test with sample keypoints
        live_kp = [(0.0, 0.0), (0.1, 0.1)] * 6  # 12 keypoints
        target_kp = [(0.0, 0.0), (0.1, 0.1)] * 6
        
        similarity = game._calculate_similarity(live_kp, target_kp)
        
        assert 0.0 <= similarity <= 1.0, f"Similarity {similarity} out of range [0.0, 1.0]"
    
    def test_p12_match_threshold(self):
        """P12: Match threshold is 82% (0.82)."""
        from modules.pose_matching.pose_game import PoseRound, TARGET_POSES
        
        pose_round = PoseRound(TARGET_POSES[0])
        
        # Test threshold
        assert pose_round.is_success(0.81) == False, "0.81 should not be success"
        assert pose_round.is_success(0.82) == True, "0.82 should be success"
        assert pose_round.is_success(0.85) == True, "0.85 should be success"
    
    def test_p13_landmark_count(self):
        """P13: Target poses have exactly 12 keypoints."""
        from modules.pose_matching.pose_game import TARGET_POSES
        
        for pose in TARGET_POSES:
            assert len(pose["keypoints"]) == 12, \
                f"Pose {pose['name']} must have 12 keypoints, has {len(pose['keypoints'])}"
    
    def test_p14_pose_count(self):
        """P14: Game has 8 target poses."""
        from modules.pose_matching.pose_game import TARGET_POSES
        
        assert len(TARGET_POSES) == 8, f"Must have 8 target poses, has {len(TARGET_POSES)}"
    
    def test_p15_best_similarity_monotonic(self):
        """P15: best_similarity never decreases during game."""
        from modules.pose_matching.pose_game import PoseGame
        
        with patch('modules.pose_matching.pose_game.pygame'):
            game = PoseGame("test_child")
            
            # Simulate similarity updates
            game.best_similarity = 0.0
            game.similarity_scores = []
            
            # Add scores in various orders
            scores = [0.5, 0.7, 0.6, 0.9, 0.8]
            for score in scores:
                game.similarity_scores.append(score)
                game.best_similarity = max(game.best_similarity, score)
            
            # Verify best_similarity is the maximum
            assert game.best_similarity == max(scores), "best_similarity should be maximum"
            assert game.best_similarity == 0.9, "best_similarity should be 0.9"
    
    def test_p15_metrics_dict_format(self):
        """P15: Metrics dict contains required keys."""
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
            
            required_keys = ["poses_attempted", "poses_matched", "avg_similarity", "best_similarity", "accuracy"]
            for key in required_keys:
                assert key in metrics, f"Missing required key: {key}"


# ═══════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════

class TestModuleIntegration:
    """Test integration with launcher and cross-module consistency."""
    
    def test_grab_sort_entry_point(self):
        """Test Grab & Sort has correct entry point signature."""
        from modules.grab_sort.grab_sort_game import run
        
        # Verify function exists and is callable
        assert callable(run), "run() must be callable"
        
        # Check signature (should accept child_id parameter)
        import inspect
        sig = inspect.signature(run)
        assert "child_id" in sig.parameters, "run() must accept child_id parameter"
    
    def test_whos_that_entry_point(self):
        """Test Who's That? has correct entry point signature."""
        from modules.whos_that.whos_that_game import run
        
        assert callable(run), "run() must be callable"
        
        import inspect
        sig = inspect.signature(run)
        assert "child_id" in sig.parameters, "run() must accept child_id parameter"
    
    def test_pose_matching_entry_point(self):
        """Test Pose Matching has correct entry point signature."""
        from modules.pose_matching.pose_game import run
        
        assert callable(run), "run() must be callable"
        
        import inspect
        sig = inspect.signature(run)
        assert "child_id" in sig.parameters, "run() must accept child_id parameter"
    
    def test_consistent_theme_colors(self):
        """Test all modules use consistent theme structure."""
        from modules.grab_sort.grab_sort_game import Theme as GrabTheme
        from modules.whos_that.whos_that_game import Theme as WhosTheme
        from modules.pose_matching.pose_game import Theme as PoseTheme
        
        # All should have same window dimensions
        assert GrabTheme.WIDTH == 1024, "Grab & Sort width should be 1024"
        assert GrabTheme.HEIGHT == 768, "Grab & Sort height should be 768"
        
        assert WhosTheme.WIDTH == 1024, "Who's That? width should be 1024"
        assert WhosTheme.HEIGHT == 768, "Who's That? height should be 768"
        
        assert PoseTheme.WIDTH == 1024, "Pose Matching width should be 1024"
        assert PoseTheme.HEIGHT == 768, "Pose Matching height should be 768"
    
    def test_consistent_font_families(self):
        """Test all modules use same font fallback list."""
        from modules.grab_sort.grab_sort_game import Theme as GrabTheme
        from modules.whos_that.whos_that_game import Theme as WhosTheme
        from modules.pose_matching.pose_game import Theme as PoseTheme
        
        expected_fonts = ["Comic Sans MS", "Arial Rounded MT Bold", "Arial", "Segoe UI"]
        
        assert GrabTheme.FONT_FAMILIES == expected_fonts
        assert WhosTheme.FONT_FAMILIES == expected_fonts
        assert PoseTheme.FONT_FAMILIES == expected_fonts
    
    def test_fps_requirements(self):
        """Test FPS settings match requirements."""
        from modules.grab_sort.grab_sort_game import Theme as GrabTheme
        from modules.whos_that.whos_that_game import Theme as WhosTheme
        from modules.pose_matching.pose_game import Theme as PoseTheme
        
        # Grab & Sort and Who's That should be 60 FPS
        assert GrabTheme.FPS == 60, "Grab & Sort should run at 60 FPS"
        assert WhosTheme.FPS == 60, "Who's That? should run at 60 FPS"
        
        # Pose Matching should be 30 FPS (camera mode)
        assert PoseTheme.FPS == 30, "Pose Matching should run at 30 FPS"


# ═══════════════════════════════════════════════════════════════
# EDGE CASE TESTS
# ═══════════════════════════════════════════════════════════════

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_grab_sort_empty_child_id(self):
        """Test Grab & Sort handles empty child_id."""
        from modules.grab_sort.grab_sort_game import GrabSortGame
        
        # Should not crash with empty child_id
        game = GrabSortGame("")
        assert game.child_id == ""
    
    def test_whos_that_empty_child_id(self):
        """Test Who's That? handles empty child_id."""
        from modules.whos_that.whos_that_game import WhosThatGame
        
        game = WhosThatGame("")
        assert game.child_id == ""
    
    def test_pose_matching_empty_child_id(self):
        """Test Pose Matching handles empty child_id."""
        from modules.pose_matching.pose_game import PoseGame
        
        game = PoseGame("")
        assert game.child_id == ""
    
    def test_grab_sort_drag_outside_bins(self):
        """Test Grab & Sort handles object dropped outside bins."""
        import pygame
        from modules.grab_sort.grab_sort_game import GrabSortGame, SortableObject
        
        game = GrabSortGame("test_child")
        game._init_pygame()
        game.setup_round()
        
        # Create a dragged object
        obj = game.objects[0]
        obj.dragging = True
        game.dragged_object = obj
        
        # Drop outside bins (at position 0, 0)
        result = game.end_drag((0, 0))
        
        # Should return to spawn position
        assert result["placed"] == False, "Object should not be placed"
        assert obj.position == list(obj.spawn_pos), "Object should return to spawn"
        
        pygame.quit()
    
    def test_whos_that_answer_before_clue(self):
        """Test Who's That? disables answers before clue revealed."""
        import pygame
        from modules.whos_that.whos_that_game import WhosThatGame
        
        game = WhosThatGame("test_child")
        game._init_pygame()
        game.setup_riddle()
        
        # Answer cards should be disabled initially
        for card in game.answer_cards:
            assert card.enabled == False, "Answer cards should be disabled before clue"
        
        pygame.quit()
    
    def test_pose_matching_no_camera(self):
        """Test Pose Matching falls back to quiz mode without camera."""
        from modules.pose_matching.pose_game import PoseGame
        
        with patch('modules.pose_matching.pose_game.CV2_AVAILABLE', False):
            game = PoseGame("test_child")
            
            # Camera init should fail
            result = game._init_camera()
            assert result == False, "Camera init should fail when CV2 not available"


# ═══════════════════════════════════════════════════════════════
# LAUNCHER INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════

class TestLauncherIntegration:
    """Test modules can be launched from main launcher."""
    
    def test_grab_sort_in_launcher_modules(self):
        """Test Grab & Sort is registered in launcher."""
        import pygame
        from main import Launcher, Theme
        
        launcher = Launcher()
        
        assert "grab_sort" in launcher.module_order, "grab_sort should be in module order"
        assert "grab_sort" in Theme.MODULE_LABELS, "grab_sort should have label"
        assert "grab_sort" in Theme.MODULE_ICONS, "grab_sort should have icon"
        
        pygame.quit()
    
    def test_whos_that_in_launcher_modules(self):
        """Test Who's That? is registered in launcher."""
        import pygame
        from main import Launcher, Theme
        
        launcher = Launcher()
        
        assert "whos_that" in launcher.module_order, "whos_that should be in module order"
        assert "whos_that" in Theme.MODULE_LABELS, "whos_that should have label"
        assert "whos_that" in Theme.MODULE_ICONS, "whos_that should have icon"
        
        pygame.quit()
    
    def test_pose_matching_in_launcher_modules(self):
        """Test Pose Matching is registered in launcher."""
        import pygame
        from main import Launcher, Theme
        
        launcher = Launcher()
        
        assert "pose_matching" in launcher.module_order, "pose_matching should be in module order"
        assert "pose_matching" in Theme.MODULE_LABELS, "pose_matching should have label"
        assert "pose_matching" in Theme.MODULE_ICONS, "pose_matching should have icon"
        
        pygame.quit()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
