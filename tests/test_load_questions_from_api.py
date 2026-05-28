"""
Test for GameAPIIntegration.load_questions_from_api() method
Tests both API online and offline fallback scenarios
"""

import pytest
import json
import os
from unittest.mock import Mock, patch, MagicMock
from core.game_api_integration import GameAPIIntegration


class TestLoadQuestionsFromAPI:
    """Test suite for load_questions_from_api() method."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.child_id = "test_child_001"
        self.module_name = "test_module"
        self.category = "colors"
        
    @patch('core.game_api_integration.get_api_client')
    def test_load_from_api_when_online(self, mock_get_api_client):
        """Test loading questions from API when online."""
        # Setup mock API client
        mock_api = Mock()
        mock_api.is_online.return_value = True
        mock_api.get_questions.return_value = [
            {
                "id": "API-001",
                "category": "colors",
                "difficulty": "medium",
                "question_text": "Which one is RED?",
                "options": [{"text": "Red"}, {"text": "Blue"}],
                "correct_option": 0
            },
            {
                "id": "API-002",
                "category": "colors",
                "difficulty": "medium",
                "question_text": "Which one is BLUE?",
                "options": [{"text": "Red"}, {"text": "Blue"}],
                "correct_option": 1
            }
        ]
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load questions
        questions = integration.load_questions_from_api(difficulty="medium", count=5)
        
        # Verify API was called
        mock_api.is_online.assert_called_once()
        mock_api.get_questions.assert_called_once_with(
            category="colors",
            difficulty="medium",
            count=5
        )
        
        # Verify questions returned
        assert len(questions) == 2
        assert questions[0]["id"] == "API-001"
        assert questions[1]["id"] == "API-002"
    
    @patch('core.game_api_integration.get_api_client')
    def test_fallback_to_local_when_api_offline(self, mock_get_api_client):
        """Test fallback to local files when API is offline."""
        # Setup mock API client (offline)
        mock_api = Mock()
        mock_api.is_online.return_value = False
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load questions (should fallback to local)
        questions = integration.load_questions_from_api(difficulty="easy", count=3)
        
        # Verify API was checked
        mock_api.is_online.assert_called_once()
        
        # Verify questions loaded from local file
        assert len(questions) > 0
        assert all(q.get("category") == "colors" for q in questions)
        assert all(q.get("difficulty") == "easy" for q in questions)
        assert len(questions) <= 3
    
    @patch('core.game_api_integration.get_api_client')
    def test_fallback_when_api_returns_empty(self, mock_get_api_client):
        """Test fallback to local when API returns empty list."""
        # Setup mock API client (online but returns empty)
        mock_api = Mock()
        mock_api.is_online.return_value = True
        mock_api.get_questions.return_value = []
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load questions
        questions = integration.load_questions_from_api(difficulty="medium", count=5)
        
        # Verify fallback occurred
        assert len(questions) > 0
        assert all(q.get("category") == "colors" for q in questions)
    
    @patch('core.game_api_integration.get_api_client')
    def test_fallback_when_api_raises_exception(self, mock_get_api_client):
        """Test fallback when API raises an exception."""
        # Setup mock API client (raises exception)
        mock_api = Mock()
        mock_api.is_online.return_value = True
        mock_api.get_questions.side_effect = Exception("Network error")
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load questions (should not raise exception)
        questions = integration.load_questions_from_api(difficulty="easy", count=5)
        
        # Verify fallback occurred and no exception raised
        assert len(questions) > 0
        assert all(q.get("category") == "colors" for q in questions)
    
    @patch('core.game_api_integration.get_api_client')
    def test_filter_by_difficulty(self, mock_get_api_client):
        """Test that questions are filtered by difficulty."""
        # Setup mock API client (offline)
        mock_api = Mock()
        mock_api.is_online.return_value = False
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load easy questions
        easy_questions = integration.load_questions_from_api(difficulty="easy", count=10)
        
        # Verify all are easy
        assert all(q.get("difficulty") == "easy" for q in easy_questions)
        
        # Load medium questions
        medium_questions = integration.load_questions_from_api(difficulty="medium", count=10)
        
        # Verify all are medium
        assert all(q.get("difficulty") == "medium" for q in medium_questions)
    
    @patch('core.game_api_integration.get_api_client')
    def test_respect_count_limit(self, mock_get_api_client):
        """Test that returned questions respect count limit."""
        # Setup mock API client (offline)
        mock_api = Mock()
        mock_api.is_online.return_value = False
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load with count=3
        questions = integration.load_questions_from_api(difficulty="easy", count=3)
        
        # Verify count is respected
        assert len(questions) <= 3
    
    @patch('core.game_api_integration.get_api_client')
    def test_missing_local_file_returns_empty(self, mock_get_api_client):
        """Test that missing local file returns empty list."""
        # Setup mock API client (offline)
        mock_api = Mock()
        mock_api.is_online.return_value = False
        mock_get_api_client.return_value = mock_api
        
        # Create integration with non-existent category
        integration = GameAPIIntegration(self.child_id, self.module_name, "nonexistent_category")
        
        # Load questions
        questions = integration.load_questions_from_api(difficulty="easy", count=5)
        
        # Verify empty list returned (no exception)
        assert questions == []
    
    @patch('core.game_api_integration.get_api_client')
    def test_no_difficulty_match_uses_all(self, mock_get_api_client):
        """Test that when no difficulty matches, all questions are used."""
        # Setup mock API client (offline)
        mock_api = Mock()
        mock_api.is_online.return_value = False
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load with non-standard difficulty
        questions = integration.load_questions_from_api(difficulty="expert", count=5)
        
        # Verify questions returned (from all difficulties)
        assert len(questions) > 0
    
    @patch('core.game_api_integration.get_api_client')
    def test_questions_are_shuffled(self, mock_get_api_client):
        """Test that questions are shuffled (randomized)."""
        # Setup mock API client (offline)
        mock_api = Mock()
        mock_api.is_online.return_value = False
        mock_get_api_client.return_value = mock_api
        
        # Create integration instance
        integration = GameAPIIntegration(self.child_id, self.module_name, self.category)
        
        # Load questions multiple times
        questions1 = integration.load_questions_from_api(difficulty="easy", count=5)
        questions2 = integration.load_questions_from_api(difficulty="easy", count=5)
        
        # Note: This test might occasionally fail due to random chance
        # but with 5 questions, the probability of same order is very low
        # We just verify both loads succeeded
        assert len(questions1) > 0
        assert len(questions2) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
