"""
Unit tests for RecommendationsUI class
"""

import unittest
from unittest.mock import Mock, MagicMock, patch, call
import pygame
from core.recommendations_ui import RecommendationsUI


class TestRecommendationsUI(unittest.TestCase):
    """Test cases for RecommendationsUI class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Initialize pygame (required for font and surface operations)
        pygame.init()
        
        # Create mock screen
        self.screen = Mock(spec=pygame.Surface)
        
        # Create mock fonts
        self.fonts = {
            'title': Mock(spec=pygame.font.Font),
            'header': Mock(spec=pygame.font.Font),
            'body': Mock(spec=pygame.font.Font),
            'small': Mock(spec=pygame.font.Font)
        }
        
        # Configure font mocks to return surfaces
        for font in self.fonts.values():
            mock_surface = Mock(spec=pygame.Surface)
            mock_surface.get_width.return_value = 100
            mock_surface.get_height.return_value = 30
            mock_rect = Mock()
            mock_rect.center = (50, 50)
            mock_surface.get_rect.return_value = mock_rect
            font.render.return_value = mock_surface
            font.get_height.return_value = 30
        
        # Create RecommendationsUI instance
        self.ui = RecommendationsUI(self.screen, self.fonts)
    
    def tearDown(self):
        """Clean up after tests."""
        pygame.quit()
    
    def test_init_with_fonts(self):
        """Test initialization with provided fonts."""
        ui = RecommendationsUI(self.screen, self.fonts)
        
        self.assertEqual(ui.screen, self.screen)
        self.assertEqual(ui.fonts, self.fonts)
    
    def test_init_without_fonts(self):
        """Test initialization creates default fonts when none provided."""
        ui = RecommendationsUI(self.screen, {})
        
        self.assertIsNotNone(ui.fonts)
        self.assertIn('title', ui.fonts)
        self.assertIn('header', ui.fonts)
        self.assertIn('body', ui.fonts)
        self.assertIn('small', ui.fonts)
    
    @patch('pygame.draw.rect')
    def test_render_basic_recommendations(self, mock_draw_rect):
        """Test rendering basic recommendations panel."""
        recommendations = {
            "recommended_difficulty": "medium",
            "message": "Great job!",
            "focus_message": "Keep practicing"
        }
        
        self.ui.render(recommendations, position=(100, 200))
        
        # Verify panel was drawn (background and border)
        self.assertGreaterEqual(mock_draw_rect.call_count, 2)
        
        # Verify fonts were used to render text
        self.fonts['header'].render.assert_called()
        self.fonts['body'].render.assert_called()
    
    @patch('pygame.draw.rect')
    def test_render_easy_difficulty(self, mock_draw_rect):
        """Test rendering with easy difficulty badge."""
        recommendations = {
            "recommended_difficulty": "easy",
            "message": "You're doing well!",
            "focus_message": "Try more challenges"
        }
        
        self.ui.render(recommendations, position=(0, 0))
        
        # Verify difficulty badge was rendered
        # Should have panel background, border, and difficulty badge
        self.assertGreaterEqual(mock_draw_rect.call_count, 3)
    
    @patch('pygame.draw.rect')
    def test_render_hard_difficulty(self, mock_draw_rect):
        """Test rendering with hard difficulty badge."""
        recommendations = {
            "recommended_difficulty": "hard",
            "message": "Challenge yourself!",
            "focus_message": "You're ready for more"
        }
        
        self.ui.render(recommendations, position=(50, 100))
        
        # Verify rendering occurred
        self.assertGreaterEqual(mock_draw_rect.call_count, 3)
    
    @patch('pygame.draw.rect')
    def test_render_missing_focus_message(self, mock_draw_rect):
        """Test rendering when focus_message is missing."""
        recommendations = {
            "recommended_difficulty": "medium",
            "message": "Keep going!"
        }
        
        # Should not raise exception
        try:
            self.ui.render(recommendations, position=(100, 100))
        except Exception as e:
            self.fail(f"render raised exception with missing focus_message: {e}")
    
    @patch('pygame.draw.rect')
    def test_render_default_values(self, mock_draw_rect):
        """Test rendering with empty recommendations dict."""
        recommendations = {}
        
        # Should use default values and not crash
        try:
            self.ui.render(recommendations, position=(0, 0))
        except Exception as e:
            self.fail(f"render raised exception with empty dict: {e}")
    
    @patch('pygame.draw.rect')
    def test_render_stats_basic(self, mock_draw_rect):
        """Test rendering basic statistics panel."""
        stats = {
            "total_sessions": 10,
            "avg_accuracy": 0.85,
            "weak_areas": ["colors", "shapes"]
        }
        
        self.ui.render_stats(stats, position=(100, 300))
        
        # Verify panel was drawn
        self.assertGreaterEqual(mock_draw_rect.call_count, 2)
        
        # Verify text rendering
        self.fonts['header'].render.assert_called()
        self.fonts['body'].render.assert_called()
    
    @patch('pygame.draw.rect')
    def test_render_stats_zero_sessions(self, mock_draw_rect):
        """Test rendering stats with zero sessions."""
        stats = {
            "total_sessions": 0,
            "avg_accuracy": 0.0,
            "weak_areas": []
        }
        
        self.ui.render_stats(stats, position=(0, 0))
        
        # Should render without errors
        self.assertGreaterEqual(mock_draw_rect.call_count, 2)
    
    @patch('pygame.draw.rect')
    def test_render_stats_high_accuracy(self, mock_draw_rect):
        """Test rendering stats with high accuracy."""
        stats = {
            "total_sessions": 25,
            "avg_accuracy": 0.98,
            "weak_areas": []
        }
        
        self.ui.render_stats(stats, position=(50, 50))
        
        # Verify progress bar was drawn
        self.assertGreaterEqual(mock_draw_rect.call_count, 4)
    
    @patch('pygame.draw.rect')
    def test_render_stats_no_weak_areas(self, mock_draw_rect):
        """Test rendering stats when no weak areas exist."""
        stats = {
            "total_sessions": 15,
            "avg_accuracy": 0.90,
            "weak_areas": []
        }
        
        self.ui.render_stats(stats, position=(100, 100))
        
        # Should render without weak areas section
        self.assertGreaterEqual(mock_draw_rect.call_count, 2)
    
    @patch('pygame.draw.rect')
    def test_render_stats_multiple_weak_areas(self, mock_draw_rect):
        """Test rendering stats with multiple weak areas."""
        stats = {
            "total_sessions": 20,
            "avg_accuracy": 0.65,
            "weak_areas": ["colors", "shapes", "numbers"]
        }
        
        self.ui.render_stats(stats, position=(0, 0))
        
        # Verify rendering
        self.assertGreaterEqual(mock_draw_rect.call_count, 2)
        
        # Verify weak areas text was rendered
        self.fonts['small'].render.assert_called()
    
    @patch('pygame.draw.rect')
    def test_render_stats_missing_fields(self, mock_draw_rect):
        """Test rendering stats with missing fields."""
        stats = {}
        
        # Should use default values and not crash
        try:
            self.ui.render_stats(stats, position=(100, 100))
        except Exception as e:
            self.fail(f"render_stats raised exception with empty dict: {e}")
    
    @patch('pygame.draw.rect')
    def test_difficulty_badge_colors(self, mock_draw_rect):
        """Test that difficulty badges use correct colors."""
        # Test easy (green)
        self.ui._render_difficulty_badge("easy", (0, 0))
        easy_call = mock_draw_rect.call_args_list[-1]
        self.assertEqual(easy_call[0][1], self.ui.COLOR_EASY)
        
        mock_draw_rect.reset_mock()
        
        # Test medium (yellow)
        self.ui._render_difficulty_badge("medium", (0, 0))
        medium_call = mock_draw_rect.call_args_list[-1]
        self.assertEqual(medium_call[0][1], self.ui.COLOR_MEDIUM)
        
        mock_draw_rect.reset_mock()
        
        # Test hard (red)
        self.ui._render_difficulty_badge("hard", (0, 0))
        hard_call = mock_draw_rect.call_args_list[-1]
        self.assertEqual(hard_call[0][1], self.ui.COLOR_HARD)
    
    @patch('pygame.draw.rect')
    def test_difficulty_badge_case_insensitive(self, mock_draw_rect):
        """Test that difficulty badge handles case variations."""
        # Test uppercase
        self.ui._render_difficulty_badge("EASY", (0, 0))
        self.assertEqual(mock_draw_rect.call_args_list[-1][0][1], self.ui.COLOR_EASY)
        
        mock_draw_rect.reset_mock()
        
        # Test mixed case
        self.ui._render_difficulty_badge("MeDiUm", (0, 0))
        self.assertEqual(mock_draw_rect.call_args_list[-1][0][1], self.ui.COLOR_MEDIUM)
    
    @patch('pygame.draw.rect')
    def test_progress_bar_zero_progress(self, mock_draw_rect):
        """Test progress bar with 0% progress."""
        self.ui._render_progress_bar(0.0, (0, 0), 200)
        
        # Should draw background and border, but no fill
        self.assertGreaterEqual(mock_draw_rect.call_count, 2)
    
    @patch('pygame.draw.rect')
    def test_progress_bar_full_progress(self, mock_draw_rect):
        """Test progress bar with 100% progress."""
        self.ui._render_progress_bar(1.0, (0, 0), 200)
        
        # Should draw background, fill, and border
        self.assertEqual(mock_draw_rect.call_count, 3)
    
    @patch('pygame.draw.rect')
    def test_progress_bar_partial_progress(self, mock_draw_rect):
        """Test progress bar with partial progress."""
        self.ui._render_progress_bar(0.75, (0, 0), 200)
        
        # Should draw background, fill, and border
        self.assertEqual(mock_draw_rect.call_count, 3)
    
    @patch('pygame.draw.rect')
    def test_progress_bar_clamping_above_one(self, mock_draw_rect):
        """Test progress bar clamps values above 1.0."""
        # Should not crash with value > 1.0
        try:
            self.ui._render_progress_bar(1.5, (0, 0), 200)
        except Exception as e:
            self.fail(f"_render_progress_bar raised exception with value > 1.0: {e}")
    
    @patch('pygame.draw.rect')
    def test_progress_bar_clamping_below_zero(self, mock_draw_rect):
        """Test progress bar clamps negative values."""
        # Should not crash with negative value
        try:
            self.ui._render_progress_bar(-0.5, (0, 0), 200)
        except Exception as e:
            self.fail(f"_render_progress_bar raised exception with negative value: {e}")
    
    @patch('pygame.draw.circle')
    def test_render_connection_status_online(self, mock_draw_circle):
        """Test rendering online connection status."""
        self.ui.render_connection_status(True, (100, 100), duration_ms=2000)
        
        # Verify circle was drawn
        mock_draw_circle.assert_called()
        
        # Verify cloud color was used
        call_args = mock_draw_circle.call_args[0]
        self.assertEqual(call_args[1], self.ui.COLOR_CLOUD)
    
    @patch('pygame.draw.circle')
    def test_render_connection_status_offline(self, mock_draw_circle):
        """Test rendering offline connection status."""
        self.ui.render_connection_status(False, (100, 100), duration_ms=2000)
        
        # Verify circle was drawn
        mock_draw_circle.assert_called()
        
        # Verify offline color was used
        call_args = mock_draw_circle.call_args[0]
        self.assertEqual(call_args[1], self.ui.COLOR_OFFLINE)
    
    def test_text_wrapping_single_line(self):
        """Test text wrapping with text that fits on one line."""
        text = "Short text"
        
        # Should not raise exception
        try:
            self.ui._render_text_wrapped(
                text, (0, 0), 500, 
                self.fonts['body'], 
                self.ui.COLOR_TEXT
            )
        except Exception as e:
            self.fail(f"_render_text_wrapped raised exception: {e}")
    
    def test_text_wrapping_multiple_lines(self):
        """Test text wrapping with long text."""
        text = "This is a very long text that should wrap across multiple lines when rendered"
        
        # Should not raise exception
        try:
            self.ui._render_text_wrapped(
                text, (0, 0), 200, 
                self.fonts['body'], 
                self.ui.COLOR_TEXT
            )
        except Exception as e:
            self.fail(f"_render_text_wrapped raised exception: {e}")
    
    def test_text_wrapping_empty_string(self):
        """Test text wrapping with empty string."""
        text = ""
        
        # Should not raise exception
        try:
            self.ui._render_text_wrapped(
                text, (0, 0), 200, 
                self.fonts['body'], 
                self.ui.COLOR_TEXT
            )
        except Exception as e:
            self.fail(f"_render_text_wrapped raised exception with empty string: {e}")
    
    @patch('pygame.draw.rect')
    def test_render_positioning(self, mock_draw_rect):
        """Test that panels are rendered at correct positions."""
        position = (150, 250)
        recommendations = {
            "recommended_difficulty": "medium",
            "message": "Test message"
        }
        
        self.ui.render(recommendations, position)
        
        # Verify first rect call (panel background) uses correct position
        first_call = mock_draw_rect.call_args_list[0]
        panel_rect = first_call[0][2]
        self.assertEqual(panel_rect.x, position[0])
        self.assertEqual(panel_rect.y, position[1])
    
    @patch('pygame.draw.rect')
    def test_render_stats_positioning(self, mock_draw_rect):
        """Test that stats panels are rendered at correct positions."""
        position = (200, 400)
        stats = {
            "total_sessions": 5,
            "avg_accuracy": 0.8
        }
        
        self.ui.render_stats(stats, position)
        
        # Verify first rect call uses correct position
        first_call = mock_draw_rect.call_args_list[0]
        panel_rect = first_call[0][2]
        self.assertEqual(panel_rect.x, position[0])
        self.assertEqual(panel_rect.y, position[1])
    
    @patch('pygame.draw.rect')
    def test_render_panel_dimensions(self, mock_draw_rect):
        """Test that panels have correct dimensions."""
        recommendations = {
            "recommended_difficulty": "medium",
            "message": "Test"
        }
        
        self.ui.render(recommendations, (0, 0))
        
        # Get panel rect from first draw call
        panel_rect = mock_draw_rect.call_args_list[0][0][2]
        
        # Verify dimensions match expected values
        self.assertEqual(panel_rect.width, 600)
        self.assertEqual(panel_rect.height, 300)
    
    @patch('pygame.draw.rect')
    def test_render_stats_panel_dimensions(self, mock_draw_rect):
        """Test that stats panels have correct dimensions."""
        stats = {"total_sessions": 10, "avg_accuracy": 0.9}
        
        self.ui.render_stats(stats, (0, 0))
        
        # Get panel rect from first draw call
        panel_rect = mock_draw_rect.call_args_list[0][0][2]
        
        # Verify dimensions
        self.assertEqual(panel_rect.width, 600)
        self.assertEqual(panel_rect.height, 250)
    
    def test_color_constants_defined(self):
        """Test that all color constants are defined."""
        self.assertIsNotNone(self.ui.COLOR_BACKGROUND)
        self.assertIsNotNone(self.ui.COLOR_PANEL)
        self.assertIsNotNone(self.ui.COLOR_TEXT)
        self.assertIsNotNone(self.ui.COLOR_HEADER)
        self.assertIsNotNone(self.ui.COLOR_EASY)
        self.assertIsNotNone(self.ui.COLOR_MEDIUM)
        self.assertIsNotNone(self.ui.COLOR_HARD)
        self.assertIsNotNone(self.ui.COLOR_PROGRESS_BG)
        self.assertIsNotNone(self.ui.COLOR_PROGRESS_FILL)
        self.assertIsNotNone(self.ui.COLOR_CLOUD)
        self.assertIsNotNone(self.ui.COLOR_OFFLINE)
    
    def test_color_constants_are_tuples(self):
        """Test that color constants are valid RGB tuples."""
        colors = [
            self.ui.COLOR_BACKGROUND,
            self.ui.COLOR_PANEL,
            self.ui.COLOR_TEXT,
            self.ui.COLOR_HEADER,
            self.ui.COLOR_EASY,
            self.ui.COLOR_MEDIUM,
            self.ui.COLOR_HARD,
            self.ui.COLOR_PROGRESS_BG,
            self.ui.COLOR_PROGRESS_FILL,
            self.ui.COLOR_CLOUD,
            self.ui.COLOR_OFFLINE
        ]
        
        for color in colors:
            self.assertIsInstance(color, tuple)
            self.assertEqual(len(color), 3)
            for component in color:
                self.assertGreaterEqual(component, 0)
                self.assertLessEqual(component, 255)


if __name__ == '__main__':
    unittest.main()
