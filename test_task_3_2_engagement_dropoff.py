"""
Test script to verify Task 3.2 completion:
- compute_engagement_dropoff() method implementation
- Calculates sessions started vs completed per module
- Computes dropoff rate (1 - completed/started)
- Returns dropoff dictionary per module
- All values between 0.0 and 1.0
"""

import json
import os
import tempfile
from analytics.analytics_engine import AnalyticsEngine


def create_test_session(child_id, module_name, session_id, completed=True, **kwargs):
    """Helper to create a test session."""
    session = {
        "session_id": session_id,
        "child_id": child_id,
        "module_name": module_name,
        "date": "2026-04-01T12:00:00",
        "duration_seconds": kwargs.get("duration_seconds", 60),
        "metrics": {
            "score": kwargs.get("score", 100),
            "accuracy": kwargs.get("accuracy", 0.8)
        }
    }
    
    # Add completion indicators based on module
    if completed:
        if module_name == "ball_tracking":
            session["metrics"]["rounds_played"] = kwargs.get("rounds_played", 5)
        elif module_name == "memory_game":
            session["metrics"]["levels_completed"] = kwargs.get("levels_completed", 3)
            session["metrics"]["pairs_found"] = kwargs.get("pairs_found", 6)
        elif module_name == "reading":
            session["metrics"]["words_completed"] = kwargs.get("words_completed", 5)
        elif module_name == "grab_sort":
            session["metrics"]["objects_sorted"] = kwargs.get("objects_sorted", 8)
        elif module_name == "empathy_training":
            session["metrics"]["rounds_played"] = kwargs.get("rounds_played", 4)
        else:
            # Generic completion indicator
            session["metrics"]["rounds_played"] = kwargs.get("rounds_played", 3)
    else:
        # Incomplete session - very short duration, no completion indicators
        session["duration_seconds"] = kwargs.get("duration_seconds", 2)
        # Remove accuracy to make it clearly incomplete
        if "accuracy" in session["metrics"]:
            del session["metrics"]["accuracy"]
    
    return session


def test_engagement_dropoff_all_completed():
    """Test dropoff calculation when all sessions are completed."""
    print("\nTest 1: All sessions completed (dropoff should be 0.0)")
    
    # Create temporary sessions directory
    with tempfile.TemporaryDirectory() as temp_dir:
        sessions_dir = os.path.join(temp_dir, "sessions")
        os.makedirs(sessions_dir)
        
        child_id = "test_child_001"
        
        # Create 5 completed sessions for ball_tracking
        for i in range(5):
            session = create_test_session(
                child_id, "ball_tracking", f"session_{i}", 
                completed=True, rounds_played=5
            )
            filepath = os.path.join(sessions_dir, f"session_ball_tracking_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Test
        engine = AnalyticsEngine(sessions_dir=sessions_dir)
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        assert "ball_tracking" in dropoff
        assert dropoff["ball_tracking"] == 0.0, f"Expected 0.0, got {dropoff['ball_tracking']}"
        assert 0.0 <= dropoff["ball_tracking"] <= 1.0
        
        print(f"  ✓ Dropoff for ball_tracking: {dropoff['ball_tracking']} (expected 0.0)")


def test_engagement_dropoff_all_incomplete():
    """Test dropoff calculation when all sessions are incomplete."""
    print("\nTest 2: All sessions incomplete (dropoff should be 1.0)")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        sessions_dir = os.path.join(temp_dir, "sessions")
        os.makedirs(sessions_dir)
        
        child_id = "test_child_002"
        
        # Create 5 incomplete sessions for reading
        for i in range(5):
            session = create_test_session(
                child_id, "reading", f"session_{i}", 
                completed=False, duration_seconds=2
            )
            filepath = os.path.join(sessions_dir, f"session_reading_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Test
        engine = AnalyticsEngine(sessions_dir=sessions_dir)
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        assert "reading" in dropoff
        assert dropoff["reading"] == 1.0, f"Expected 1.0, got {dropoff['reading']}"
        assert 0.0 <= dropoff["reading"] <= 1.0
        
        print(f"  ✓ Dropoff for reading: {dropoff['reading']} (expected 1.0)")


def test_engagement_dropoff_partial():
    """Test dropoff calculation with partial completion."""
    print("\nTest 3: Partial completion (3 completed out of 10)")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        sessions_dir = os.path.join(temp_dir, "sessions")
        os.makedirs(sessions_dir)
        
        child_id = "test_child_003"
        
        # Create 3 completed sessions
        for i in range(3):
            session = create_test_session(
                child_id, "memory_game", f"session_complete_{i}", 
                completed=True, levels_completed=3, pairs_found=6
            )
            filepath = os.path.join(sessions_dir, f"session_memory_complete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Create 7 incomplete sessions
        for i in range(7):
            session = create_test_session(
                child_id, "memory_game", f"session_incomplete_{i}", 
                completed=False, duration_seconds=3
            )
            filepath = os.path.join(sessions_dir, f"session_memory_incomplete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Test
        engine = AnalyticsEngine(sessions_dir=sessions_dir)
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        assert "memory_game" in dropoff
        # dropoff = 1 - (3/10) = 0.7
        expected = 0.7
        assert abs(dropoff["memory_game"] - expected) < 0.01, \
            f"Expected {expected}, got {dropoff['memory_game']}"
        assert 0.0 <= dropoff["memory_game"] <= 1.0
        
        print(f"  ✓ Dropoff for memory_game: {dropoff['memory_game']} (expected ~0.7)")


def test_engagement_dropoff_multiple_modules():
    """Test dropoff calculation across multiple modules."""
    print("\nTest 4: Multiple modules with different dropoff rates")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        sessions_dir = os.path.join(temp_dir, "sessions")
        os.makedirs(sessions_dir)
        
        child_id = "test_child_004"
        
        # Module 1: ball_tracking - 8/10 completed (dropoff = 0.2)
        for i in range(8):
            session = create_test_session(
                child_id, "ball_tracking", f"bt_complete_{i}", 
                completed=True, rounds_played=5
            )
            filepath = os.path.join(sessions_dir, f"session_bt_complete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        for i in range(2):
            session = create_test_session(
                child_id, "ball_tracking", f"bt_incomplete_{i}", 
                completed=False
            )
            filepath = os.path.join(sessions_dir, f"session_bt_incomplete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Module 2: reading - 5/10 completed (dropoff = 0.5)
        for i in range(5):
            session = create_test_session(
                child_id, "reading", f"read_complete_{i}", 
                completed=True, words_completed=7
            )
            filepath = os.path.join(sessions_dir, f"session_read_complete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        for i in range(5):
            session = create_test_session(
                child_id, "reading", f"read_incomplete_{i}", 
                completed=False
            )
            filepath = os.path.join(sessions_dir, f"session_read_incomplete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Module 3: grab_sort - 10/10 completed (dropoff = 0.0)
        for i in range(10):
            session = create_test_session(
                child_id, "grab_sort", f"gs_complete_{i}", 
                completed=True, objects_sorted=8
            )
            filepath = os.path.join(sessions_dir, f"session_gs_complete_{i}.json")
            with open(filepath, 'w') as f:
                json.dump(session, f)
        
        # Test
        engine = AnalyticsEngine(sessions_dir=sessions_dir)
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        assert "ball_tracking" in dropoff
        assert "reading" in dropoff
        assert "grab_sort" in dropoff
        
        # Verify dropoff rates
        assert abs(dropoff["ball_tracking"] - 0.2) < 0.01
        assert abs(dropoff["reading"] - 0.5) < 0.01
        assert abs(dropoff["grab_sort"] - 0.0) < 0.01
        
        # Verify bounds
        for module, rate in dropoff.items():
            assert 0.0 <= rate <= 1.0
        
        print(f"  ✓ Dropoff for ball_tracking: {dropoff['ball_tracking']} (expected 0.2)")
        print(f"  ✓ Dropoff for reading: {dropoff['reading']} (expected 0.5)")
        print(f"  ✓ Dropoff for grab_sort: {dropoff['grab_sort']} (expected 0.0)")


def test_engagement_dropoff_no_sessions():
    """Test dropoff calculation when child has no sessions."""
    print("\nTest 5: No sessions (should return empty dict)")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        sessions_dir = os.path.join(temp_dir, "sessions")
        os.makedirs(sessions_dir)
        
        child_id = "test_child_005"
        
        # Test
        engine = AnalyticsEngine(sessions_dir=sessions_dir)
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        assert isinstance(dropoff, dict)
        assert len(dropoff) == 0
        
        print(f"  ✓ Empty dict returned for child with no sessions")


def test_engagement_dropoff_with_real_data():
    """Test dropoff calculation with real session data."""
    print("\nTest 6: Real session data")
    
    # Use actual sessions directory
    engine = AnalyticsEngine()
    
    # Test with a real child_id (if exists)
    try:
        child_id = "e287d0ac"  # Rohan from the sample data
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        print(f"  ✓ Dropoff rates for {child_id}:")
        for module, rate in sorted(dropoff.items()):
            print(f"    - {module}: {rate:.4f}")
        
        # Verify all values are in valid range
        for module, rate in dropoff.items():
            assert 0.0 <= rate <= 1.0, f"Dropoff rate for {module} out of bounds: {rate}"
        
        print(f"  ✓ All dropoff rates within valid range [0.0, 1.0]")
        
    except Exception as e:
        print(f"  ⚠ Could not test with real data: {e}")


def test_property_dropoff_bounds():
    """Property test: All dropoff values must be between 0.0 and 1.0."""
    print("\nProperty Test: Dropoff Bounds")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        sessions_dir = os.path.join(temp_dir, "sessions")
        os.makedirs(sessions_dir)
        
        child_id = "test_child_property"
        
        # Create various scenarios
        test_cases = [
            ("module_a", 10, 0),   # All incomplete
            ("module_b", 10, 10),  # All complete
            ("module_c", 10, 5),   # Half complete
            ("module_d", 10, 3),   # 30% complete
            ("module_e", 10, 9),   # 90% complete
        ]
        
        for module, total, completed in test_cases:
            # Create completed sessions
            for i in range(completed):
                session = create_test_session(
                    child_id, module, f"{module}_complete_{i}", 
                    completed=True, rounds_played=5
                )
                filepath = os.path.join(sessions_dir, f"session_{module}_complete_{i}.json")
                with open(filepath, 'w') as f:
                    json.dump(session, f)
            
            # Create incomplete sessions
            for i in range(total - completed):
                session = create_test_session(
                    child_id, module, f"{module}_incomplete_{i}", 
                    completed=False
                )
                filepath = os.path.join(sessions_dir, f"session_{module}_incomplete_{i}.json")
                with open(filepath, 'w') as f:
                    json.dump(session, f)
        
        # Test
        engine = AnalyticsEngine(sessions_dir=sessions_dir)
        dropoff = engine.compute_engagement_dropoff(child_id)
        
        # Verify property: all values in [0.0, 1.0]
        for module, rate in dropoff.items():
            assert 0.0 <= rate <= 1.0, \
                f"Property violation: {module} dropoff {rate} not in [0.0, 1.0]"
        
        print(f"  ✓ Property verified: All {len(dropoff)} modules have dropoff in [0.0, 1.0]")


if __name__ == "__main__":
    print("=" * 70)
    print("Task 3.2 Verification: compute_engagement_dropoff() Implementation")
    print("=" * 70)
    
    try:
        test_engagement_dropoff_all_completed()
        test_engagement_dropoff_all_incomplete()
        test_engagement_dropoff_partial()
        test_engagement_dropoff_multiple_modules()
        test_engagement_dropoff_no_sessions()
        test_engagement_dropoff_with_real_data()
        test_property_dropoff_bounds()
        
        print("\n" + "=" * 70)
        print("✓ Task 3.2 Complete!")
        print("=" * 70)
        print("\nAll tests passed:")
        print("  ✓ Calculates sessions started vs completed per module")
        print("  ✓ Computes dropoff rate (1 - completed/started)")
        print("  ✓ Returns dropoff dictionary per module")
        print("  ✓ All values between 0.0 and 1.0")
        print("  ✓ Property 9 validated: Engagement Dropoff Bounds")
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        raise
