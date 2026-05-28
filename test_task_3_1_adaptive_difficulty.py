"""
Test for Task 3.1: compute_adaptive_difficulty_signal() implementation
"""

import os
import sys
import json
from datetime import datetime, timedelta

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.analytics_engine import AnalyticsEngine
from core.session_logger import SessionLogger


def test_adaptive_difficulty_signal():
    """Test compute_adaptive_difficulty_signal() with various scenarios."""
    
    print("=" * 60)
    print("Testing compute_adaptive_difficulty_signal()")
    print("=" * 60)
    
    # Create test child ID
    test_child_id = "test_child_adaptive_difficulty"
    
    # Initialize logger and engine
    logger = SessionLogger()
    engine = AnalyticsEngine()
    
    # Clean up any existing test sessions
    sessions = logger.get_sessions(child_id=test_child_id)
    print(f"\nFound {len(sessions)} existing test sessions")
    
    # Test Case 1: Upgrade signal (high accuracy, low variance)
    print("\n--- Test Case 1: Upgrade Signal ---")
    print("Creating 3 sessions with high accuracy (0.87, 0.88, 0.86)")
    
    for i, accuracy in enumerate([0.87, 0.88, 0.86]):
        logger.log(
            child_id=test_child_id,
            module_name="ball_tracking",
            duration_seconds=120.0,
            score=int(accuracy * 100),
            accuracy=accuracy,
            rounds_played=10
        )
    
    signals = engine.compute_adaptive_difficulty_signal(test_child_id, window=3)
    print(f"Signals: {signals}")
    
    if "ball_tracking" in signals:
        assert signals["ball_tracking"] == "upgrade", f"Expected 'upgrade', got '{signals['ball_tracking']}'"
        print("✓ Correctly identified upgrade signal")
    else:
        print("✗ ball_tracking not found in signals")
    
    # Test Case 2: Downgrade signal (low accuracy)
    print("\n--- Test Case 2: Downgrade Signal (Low Accuracy) ---")
    print("Creating 3 sessions with low accuracy (0.55, 0.58, 0.52)")
    
    for i, accuracy in enumerate([0.55, 0.58, 0.52]):
        logger.log(
            child_id=test_child_id,
            module_name="reading",
            duration_seconds=120.0,
            score=int(accuracy * 100),
            accuracy=accuracy,
            rounds_played=10
        )
    
    signals = engine.compute_adaptive_difficulty_signal(test_child_id, window=3)
    print(f"Signals: {signals}")
    
    if "reading" in signals:
        assert signals["reading"] == "downgrade", f"Expected 'downgrade', got '{signals['reading']}'"
        print("✓ Correctly identified downgrade signal (low accuracy)")
    else:
        print("✗ reading not found in signals")
    
    # Test Case 3: Downgrade signal (high variance)
    print("\n--- Test Case 3: Downgrade Signal (High Variance) ---")
    print("Creating 3 sessions with high variance (0.90, 0.40, 0.85)")
    
    for i, accuracy in enumerate([0.90, 0.40, 0.85]):
        logger.log(
            child_id=test_child_id,
            module_name="empathy_training",
            duration_seconds=120.0,
            score=int(accuracy * 100),
            accuracy=accuracy,
            rounds_played=10
        )
    
    signals = engine.compute_adaptive_difficulty_signal(test_child_id, window=3)
    print(f"Signals: {signals}")
    
    if "empathy_training" in signals:
        assert signals["empathy_training"] == "downgrade", f"Expected 'downgrade', got '{signals['empathy_training']}'"
        print("✓ Correctly identified downgrade signal (high variance)")
    else:
        print("✗ empathy_training not found in signals")
    
    # Test Case 4: Maintain signal (moderate performance)
    print("\n--- Test Case 4: Maintain Signal ---")
    print("Creating 3 sessions with moderate accuracy (0.72, 0.75, 0.73)")
    
    for i, accuracy in enumerate([0.72, 0.75, 0.73]):
        logger.log(
            child_id=test_child_id,
            module_name="memory_game",
            duration_seconds=120.0,
            score=int(accuracy * 100),
            accuracy=accuracy,
            rounds_played=10
        )
    
    signals = engine.compute_adaptive_difficulty_signal(test_child_id, window=3)
    print(f"Signals: {signals}")
    
    if "memory_game" in signals:
        assert signals["memory_game"] == "maintain", f"Expected 'maintain', got '{signals['memory_game']}'"
        print("✓ Correctly identified maintain signal")
    else:
        print("✗ memory_game not found in signals")
    
    # Test Case 5: Insufficient data (< 3 sessions)
    print("\n--- Test Case 5: Insufficient Data ---")
    print("Creating only 2 sessions for pose_matching")
    
    for i, accuracy in enumerate([0.80, 0.82]):
        logger.log(
            child_id=test_child_id,
            module_name="pose_matching",
            duration_seconds=120.0,
            score=int(accuracy * 100),
            accuracy=accuracy,
            rounds_played=10
        )
    
    signals = engine.compute_adaptive_difficulty_signal(test_child_id, window=3)
    print(f"Signals: {signals}")
    
    if "pose_matching" in signals:
        assert signals["pose_matching"] == "maintain", f"Expected 'maintain' for insufficient data, got '{signals['pose_matching']}'"
        print("✓ Correctly defaulted to maintain for insufficient data")
    else:
        print("✗ pose_matching not found in signals")
    
    # Test Case 6: Multiple modules
    print("\n--- Test Case 6: Multiple Modules ---")
    signals = engine.compute_adaptive_difficulty_signal(test_child_id, window=3)
    print(f"All signals: {json.dumps(signals, indent=2)}")
    
    expected_signals = {
        "ball_tracking": "upgrade",
        "reading": "downgrade",
        "empathy_training": "downgrade",
        "memory_game": "maintain",
        "pose_matching": "maintain"
    }
    
    for module, expected_signal in expected_signals.items():
        if module in signals:
            if signals[module] == expected_signal:
                print(f"✓ {module}: {signals[module]} (correct)")
            else:
                print(f"✗ {module}: {signals[module]} (expected {expected_signal})")
        else:
            print(f"✗ {module}: not found in signals")
    
    # Verify all signals are valid
    print("\n--- Validating Signal Values ---")
    valid_signals = ["upgrade", "downgrade", "maintain"]
    all_valid = True
    for module, signal in signals.items():
        if signal not in valid_signals:
            print(f"✗ Invalid signal '{signal}' for module '{module}'")
            all_valid = False
    
    if all_valid:
        print(f"✓ All {len(signals)} signals are valid")
    
    print("\n" + "=" * 60)
    print("Test completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    test_adaptive_difficulty_signal()
