"""
Unit tests for OfflineFallback utility class
"""

import unittest
import json
import csv
import os
import tempfile
import shutil
from core.offline_fallback import OfflineFallback


class TestOfflineFallback(unittest.TestCase):
    """Test cases for OfflineFallback class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary directory for test files
        self.test_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir)
        
        # Create assets/questions directory
        os.makedirs("assets/questions", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.chdir(self.original_cwd)
        shutil.rmtree(self.test_dir)
    
    def test_load_local_questions_success(self):
        """Test loading questions from local file."""
        # Create test questions file
        test_questions = [
            {"question": "Q1", "difficulty": "easy"},
            {"question": "Q2", "difficulty": "easy"},
            {"question": "Q3", "difficulty": "medium"}
        ]
        
        with open("assets/questions/colors.json", 'w') as f:
            json.dump(test_questions, f)
        
        # Load questions
        questions = OfflineFallback.load_local_questions("colors", difficulty="easy", count=2)
        
        # Verify
        self.assertEqual(len(questions), 2)
        self.assertEqual(questions[0]["difficulty"], "easy")
    
    def test_load_local_questions_missing_file(self):
        """Test loading questions when file doesn't exist."""
        # Try to load from non-existent file
        questions = OfflineFallback.load_local_questions("nonexistent", difficulty="easy", count=10)
        
        # Should return empty list
        self.assertEqual(questions, [])
    
    def test_load_local_questions_invalid_json(self):
        """Test loading questions from corrupted JSON file."""
        # Create invalid JSON file
        with open("assets/questions/corrupted.json", 'w') as f:
            f.write("{invalid json")
        
        # Try to load
        questions = OfflineFallback.load_local_questions("corrupted", difficulty="easy", count=10)
        
        # Should return empty list
        self.assertEqual(questions, [])
    
    def test_load_local_questions_no_difficulty_match(self):
        """Test loading questions when no questions match difficulty."""
        # Create test questions with only hard difficulty
        test_questions = [
            {"question": "Q1", "difficulty": "hard"},
            {"question": "Q2", "difficulty": "hard"}
        ]
        
        with open("assets/questions/test.json", 'w') as f:
            json.dump(test_questions, f)
        
        # Load with easy difficulty
        questions = OfflineFallback.load_local_questions("test", difficulty="easy", count=10)
        
        # Should return all questions (fallback)
        self.assertEqual(len(questions), 2)
    
    def test_save_session_locally_new_file(self):
        """Test saving session to new CSV file."""
        session_data = {
            "session_id": "test_001",
            "child_id": "child_001",
            "module": "test_module",
            "score": 100,
            "accuracy": 0.95
        }
        
        # Save session
        OfflineFallback.save_session_locally(session_data)
        
        # Verify file was created
        self.assertTrue(os.path.exists("logs/sessions_local.csv"))
        
        # Read and verify content
        with open("logs/sessions_local.csv", 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["child_id"], "child_001")
            self.assertEqual(rows[0]["score"], "100")
    
    def test_save_session_locally_append(self):
        """Test appending session to existing CSV file."""
        # Save first session
        session1 = {"session_id": "001", "child_id": "child_001", "score": 100}
        OfflineFallback.save_session_locally(session1)
        
        # Save second session
        session2 = {"session_id": "002", "child_id": "child_001", "score": 200}
        OfflineFallback.save_session_locally(session2)
        
        # Verify both sessions are in file
        with open("logs/sessions_local.csv", 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertEqual(len(rows), 2)
    
    def test_get_local_stats_no_file(self):
        """Test getting stats when no local file exists."""
        stats = OfflineFallback.get_local_stats("child_001")
        
        # Should return default stats
        self.assertEqual(stats["total_sessions"], 0)
        self.assertEqual(stats["avg_accuracy"], 0.0)
        self.assertEqual(stats["modules_played"], [])
    
    def test_get_local_stats_with_sessions(self):
        """Test getting stats from local sessions."""
        # Create test sessions
        sessions = [
            {"session_id": "001", "child_id": "child_001", "module": "reading", 
             "score": "100", "accuracy": "0.9", "category": "words"},
            {"session_id": "002", "child_id": "child_001", "module": "math", 
             "score": "80", "accuracy": "0.8", "category": "numbers"},
            {"session_id": "003", "child_id": "child_002", "module": "reading", 
             "score": "90", "accuracy": "0.85", "category": "words"}
        ]
        
        # Write sessions to CSV
        with open("logs/sessions_local.csv", 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=sessions[0].keys())
            writer.writeheader()
            writer.writerows(sessions)
        
        # Get stats for child_001
        stats = OfflineFallback.get_local_stats("child_001")
        
        # Verify
        self.assertEqual(stats["total_sessions"], 2)
        self.assertAlmostEqual(stats["avg_accuracy"], 0.85, places=2)
        self.assertAlmostEqual(stats["avg_score"], 90.0, places=2)
        self.assertIn("reading", stats["modules_played"])
        self.assertIn("math", stats["modules_played"])
    
    def test_get_local_stats_weak_areas(self):
        """Test identification of weak areas."""
        # Create sessions with low accuracy in one category
        sessions = [
            {"session_id": "001", "child_id": "child_001", "category": "colors", 
             "accuracy": "0.6", "score": "60", "module": "test"},
            {"session_id": "002", "child_id": "child_001", "category": "shapes", 
             "accuracy": "0.9", "score": "90", "module": "test"}
        ]
        
        # Write sessions
        with open("logs/sessions_local.csv", 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=sessions[0].keys())
            writer.writeheader()
            writer.writerows(sessions)
        
        # Get stats
        stats = OfflineFallback.get_local_stats("child_001")
        
        # Verify weak areas (< 70% accuracy)
        self.assertIn("colors", stats["weak_areas"])
        self.assertNotIn("shapes", stats["weak_areas"])


if __name__ == '__main__':
    unittest.main()
