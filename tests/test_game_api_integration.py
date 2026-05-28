"""
Unit tests for GameAPIIntegration mixin class
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
import os
import tempfile
import shutil
from core.game_api_integration import GameAPIIntegration


class TestGameAPIIntegration(unittest.TestCase):
    """Test cases for GameAPIIntegration class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.child_id = "test_child_001"
        self.module_name = "test_module"
        self.category = "colors"
        
        # Create a test instance
        with patch('core.game_api_integration.get_api_client'):
            self.integration = GameAPIIntegration(
                child_id=self.child_id,
                module_name=self.module_name,
                category=self.category
            )
            self.integration.api_client = Mock()
    
    def test_init(self):
        """Test initialization of GameAPIIntegration."""
        self.assertEqual(self.integration.child_id, self.child_id)
        self.assertEqual(self.integration.module_name, self.module_name)
        self.assertEqual(self.integration.category, self.category)
        self.assertIsNone(self.integration._api_available)
    
    def test_load_questions_from_api_online(self):
        """Test loading questions from API when online."""
        # Mock API response
        mock_questions = [
            {"question": "What color is the sky?", "difficulty": "easy"},
            {"question": "What color is grass?", "difficulty": "easy"}
        ]
        
        self.integration.api_client.is_online.return_value = True
        self.integration.api_client.get_questions.return_value = mock_questions
        
        # Load questions
        questions = self.integration.load_questions_from_api(difficulty="easy", count=2)
        
        # Verify
        self.assertEqual(len(questions), 2)
        self.assertEqual(questions, mock_questions)
        self.integration.api_client.get_questions.assert_called_once_with(
            category=self.category,
            difficulty="easy",
            count=2
        )
    
    def test_load_questions_from_api_offline_fallback(self):
        """Test loading questions falls back to local when API offline."""
        # Mock API offline
        self.integration.api_client.is_online.return_value = False
        
        # Create temporary test file
        test_questions = [
            {"question": "Test Q1", "difficulty": "medium"},
            {"question": "Test Q2", "difficulty": "medium"}
        ]
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create assets/questions directory
            questions_dir = os.path.join(tmpdir, "assets", "questions")
            os.makedirs(questions_dir, exist_ok=True)
            
            # Write test questions
            test_file = os.path.join(questions_dir, f"{self.category}.json")
            with open(test_file, 'w') as f:
                json.dump(test_questions, f)
            
            # Patch the file path
            with patch('os.path.exists', return_value=True):
                with patch('builtins.open', unittest.mock.mock_open(read_data=json.dumps(test_questions))):
                    questions = self.integration.load_questions_from_api(difficulty="medium", count=2)
            
            # Verify fallback worked
            self.assertGreater(len(questions), 0)
    
    def test_load_questions_never_raises_exception(self):
        """Test that load_questions never raises exceptions."""
        # Mock API to raise exception
        self.integration.api_client.is_online.side_effect = Exception("Network error")
        
        # Should not raise exception
        try:
            questions = self.integration.load_questions_from_api()
            # Should return empty list on failure
            self.assertIsInstance(questions, list)
        except Exception as e:
            self.fail(f"load_questions_from_api raised exception: {e}")
    
    def test_save_session_async_callback(self):
        """Test async session save with callback."""
        import time
        
        # Mock API
        self.integration.api_client.is_online.return_value = True
        self.integration.api_client.save_session.return_value = {"status": "success"}
        
        # Callback to track completion
        callback_called = []
        
        def test_callback(result):
            callback_called.append(result)
        
        # Save session
        metrics = {"score": 100, "accuracy": 0.95, "duration": 120.5}
        self.integration.save_session_async(metrics, callback=test_callback)
        
        # Wait for async operation
        time.sleep(0.5)
        
        # Verify callback was called
        self.assertEqual(len(callback_called), 1)
        self.assertIsNotNone(callback_called[0])
    
    def test_save_session_async_no_blocking(self):
        """Test that save_session_async returns immediately."""
        import time
        
        # Mock slow API
        def slow_save(data):
            time.sleep(2)
            return {"status": "success"}
        
        self.integration.api_client.is_online.return_value = True
        self.integration.api_client.save_session.side_effect = slow_save
        
        # Measure time
        start = time.time()
        metrics = {"score": 100}
        self.integration.save_session_async(metrics)
        elapsed = time.time() - start
        
        # Should return immediately (< 0.5 seconds)
        self.assertLess(elapsed, 0.5)
    
    def test_get_recommendations_online(self):
        """Test getting recommendations when API is online."""
        # Mock API response
        mock_recommendations = {
            "recommended_difficulty": "hard",
            "message": "Great job!",
            "focus_message": "Keep practicing"
        }
        
        self.integration.api_client.is_online.return_value = True
        self.integration.api_client.get_recommendations.return_value = mock_recommendations
        
        # Get recommendations
        recommendations = self.integration.get_recommendations()
        
        # Verify
        self.assertIsNotNone(recommendations)
        self.assertEqual(recommendations["recommended_difficulty"], "hard")
        self.integration.api_client.get_recommendations.assert_called_once()
    
    def test_get_recommendations_offline(self):
        """Test getting recommendations when API is offline."""
        # Mock API offline
        self.integration.api_client.is_online.return_value = False
        
        # Get recommendations
        recommendations = self.integration.get_recommendations()
        
        # Should return None when offline
        self.assertIsNone(recommendations)
    
    def test_is_api_available_caching(self):
        """Test that is_api_available caches the result."""
        # Mock API
        self.integration.api_client.is_online.return_value = True
        
        # First call
        result1 = self.integration.is_api_available()
        
        # Second call
        result2 = self.integration.is_api_available()
        
        # Verify
        self.assertTrue(result1)
        self.assertTrue(result2)
        
        # Should only call is_online once (cached)
        self.integration.api_client.is_online.assert_called_once()


if __name__ == '__main__':
    unittest.main()
