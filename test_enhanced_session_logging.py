"""
Test Enhanced Session Logging with module_extras
=================================================
Demonstrates the new session logging system with module-specific metrics.
"""

import os
import sys
import json

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from core.session_logger import SessionLogger
from analytics.session_analytics import SessionAnalytics


def test_grab_sort_session():
    """Test logging a Grab & Sort session with module_extras."""
    print("\n" + "="*60)
    print("Test 1: Grab & Sort Session with module_extras")
    print("="*60 + "\n")
    
    logger = SessionLogger()
    
    # Simulate a Grab & Sort session
    session_id = logger.log(
        child_id="test_child_001",
        module_name="grab_sort",
        duration_seconds=245.5,
        score=75,
        accuracy=0.75,
        rounds_played=10,
        module_extras={
            "objects_sorted": 10,
            "wrong_bins": 2,
            "wrong_bin_detail": {
                "apple→vehicles": 1,
                "car→fruits": 1
            },
            "categories_seen": ["Fruits", "Vehicles", "Animals"],
            "streak_max": 5,
            "difficulty_level": "MEDIUM"
        },
        question_attempts=[
            {
                "content_id": "q1",
                "answer_given": "Fruits",
                "correct_answer": "Fruits",
                "is_correct": True,
                "time_taken_ms": 3200
            },
            {
                "content_id": "q2",
                "answer_given": "Vehicles",
                "correct_answer": "Fruits",
                "is_correct": False,
                "time_taken_ms": 1800
            },
        ]
    )
    
    print(f"✓ Session logged: {session_id}")
    print(f"  Module: grab_sort")
    print(f"  Score: 75, Accuracy: 75%, Rounds: 10")
    print(f"  Wrong bins: 2 (apple→vehicles, car→fruits)")


def test_empathy_training_session():
    """Test logging an Empathy Training session with emotion confusion data."""
    print("\n" + "="*60)
    print("Test 2: Empathy Training Session with emotion_confusion_matrix")
    print("="*60 + "\n")
    
    logger = SessionLogger()
    
    # Simulate an Empathy Training session
    session_id = logger.log(
        child_id="test_child_001",
        module_name="empathy_training",
        duration_seconds=320.0,
        score=60,
        accuracy=0.60,
        rounds_played=15,
        module_extras={
            "emotion_attempts": [
                {"shown": "happy", "chosen": "happy"},
                {"shown": "sad", "chosen": "sad"},
                {"shown": "worried", "chosen": "scared"},  # Confusion!
                {"shown": "scared", "chosen": "worried"},  # Confusion!
                {"shown": "happy", "chosen": "happy"},
            ],
            "scenario_ids_seen": ["scenario_1", "scenario_2", "scenario_3"],
            "correct_emotions": 9,
            "incorrect_emotions": 6,
        }
    )
    
    print(f"✓ Session logged: {session_id}")
    print(f"  Module: empathy_training")
    print(f"  Score: 60, Accuracy: 60%, Rounds: 15")
    print(f"  Emotion confusion detected: worried↔scared")


def test_whos_that_session():
    """Test logging a Who's That session with clue dependency data."""
    print("\n" + "="*60)
    print("Test 3: Who's That Session with clue_dependency_score")
    print("="*60 + "\n")
    
    logger = SessionLogger()
    
    # Simulate a Who's That session
    session_id = logger.log(
        child_id="test_child_001",
        module_name="whos_that",
        duration_seconds=280.0,
        score=85,
        accuracy=0.85,
        rounds_played=20,
        module_extras={
            "riddles_solved": 17,
            "avg_clues_used": 1.8,
            "clue_strategy": [
                {"riddle_id": "elephant", "clues": ["habitat"]},
                {"riddle_id": "lion", "clues": ["sound", "feature"]},
                {"riddle_id": "giraffe", "clues": ["feature"]},
            ],
            "total_stars": 51,
            "clue_dependency_score": 0.6  # 0-1, higher = more clues needed
        }
    )
    
    print(f"✓ Session logged: {session_id}")
    print(f"  Module: whos_that")
    print(f"  Score: 85, Accuracy: 85%, Rounds: 20")
    print(f"  Clue dependency: 0.6 (moderate scaffolding needed)")


def test_analytics_extraction():
    """Test extracting analytics from the logged sessions."""
    print("\n" + "="*60)
    print("Test 4: Extract Analytics from Enhanced Sessions")
    print("="*60 + "\n")
    
    analytics = SessionAnalytics()
    data = analytics.get_complete_dashboard_data("test_child_001")
    
    print("Engagement Metrics:")
    print(f"  Total sessions: {data['engagement']['total_sessions']}")
    print(f"  Avg duration: {data['engagement']['avg_session_duration_minutes']:.1f} min")
    print(f"  Module frequency: {data['engagement']['module_selection_frequency']}")
    
    print("\nAccuracy Metrics:")
    print(f"  Overall accuracy: {data['accuracy']['overall_accuracy_pct']:.1f}%")
    print(f"  Per-module accuracy: {data['accuracy']['per_module_accuracy']}")
    print(f"  Max streak: {data['accuracy']['streak_max']}")
    
    print("\nPattern Metrics (UNIQUE):")
    print(f"  Weakest module: {data['pattern']['weakest_module']}")
    print(f"  Emotion confusion: {data['pattern']['emotion_confusion_matrix']}")
    print(f"  Clue dependency: {data['pattern']['clue_dependency_score']}")
    print(f"  Wrong categories: {data['pattern']['wrong_category_pattern']}")
    
    print("\n✓ Analytics extraction successful!")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("ENHANCED SESSION LOGGING - PROOF OF CONCEPT")
    print("="*60)
    
    test_grab_sort_session()
    test_empathy_training_session()
    test_whos_that_session()
    test_analytics_extraction()
    
    print("\n" + "="*60)
    print("ALL TESTS COMPLETE")
    print("="*60)
    print("\nNext steps:")
    print("1. Update each game module to use the new session logging format")
    print("2. Integrate analytics into the dashboard")
    print("3. Add visualization for emotion confusion matrix")
    print("4. Add visualization for clue dependency quadrants")
    print("\nSession files saved to: data/sessions/")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
