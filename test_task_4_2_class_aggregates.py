"""
Test Task 4.2: compute_class_aggregates() Implementation
=========================================================
Validates that class-level aggregation works correctly across multiple students.
"""

import os
import sys
import json
import datetime

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.analytics_engine import AnalyticsEngine


def test_compute_class_aggregates_basic():
    """Test basic class aggregates computation with multiple students."""
    print("\n" + "=" * 60)
    print("TEST: Basic Class Aggregates Computation")
    print("=" * 60)
    
    # Initialize engine
    engine = AnalyticsEngine()
    
    # Use multiple test child IDs
    child_ids = ["test_child_adaptive_difficulty", "aanya_age6"]
    
    print(f"\nComputing class aggregates for {len(child_ids)} students...")
    print(f"Child IDs: {child_ids}")
    
    # Compute class aggregates
    aggregates = engine.compute_class_aggregates(child_ids)
    
    # Validate structure
    assert "avg_accuracy_per_module" in aggregates, "Missing avg_accuracy_per_module"
    assert "avg_accuracy_per_week" in aggregates, "Missing avg_accuracy_per_week"
    assert "sessions_completed_count" in aggregates, "Missing sessions_completed_count"
    assert "sessions_completed_trend" in aggregates, "Missing sessions_completed_trend"
    assert "students_at_risk" in aggregates, "Missing students_at_risk"
    assert "avg_session_duration_vs_target" in aggregates, "Missing avg_session_duration_vs_target"
    
    print("\n✓ All required fields present")
    
    # Validate avg_accuracy_per_module
    print(f"\nAverage Accuracy Per Module:")
    for module, accuracy in aggregates["avg_accuracy_per_module"].items():
        print(f"  {module}: {accuracy:.2%}")
        assert 0.0 <= accuracy <= 1.0, f"Accuracy out of bounds for {module}: {accuracy}"
    
    print("✓ All module accuracies within bounds [0.0, 1.0]")
    
    # Validate avg_accuracy_per_week
    print(f"\nAverage Accuracy Per Week (last 4 weeks):")
    assert len(aggregates["avg_accuracy_per_week"]) == 4, "Should have exactly 4 weeks"
    for i, week_acc in enumerate(aggregates["avg_accuracy_per_week"]):
        print(f"  Week {i+1}: {week_acc:.2%}")
        assert 0.0 <= week_acc <= 1.0, f"Weekly accuracy out of bounds: {week_acc}"
    
    print("✓ All weekly accuracies within bounds [0.0, 1.0]")
    
    # Validate sessions_completed_count
    print(f"\nSessions Completed Count: {aggregates['sessions_completed_count']}")
    assert aggregates["sessions_completed_count"] >= 0, "Sessions count should be non-negative"
    print("✓ Sessions count is non-negative")
    
    # Validate sessions_completed_trend
    print(f"Sessions Completed Trend: {aggregates['sessions_completed_trend']}")
    assert aggregates["sessions_completed_trend"] in ["increasing", "decreasing", "stable"], \
        f"Invalid trend: {aggregates['sessions_completed_trend']}"
    print("✓ Trend is valid (increasing/decreasing/stable)")
    
    # Validate students_at_risk
    print(f"\nStudents At Risk: {aggregates['students_at_risk']}")
    assert isinstance(aggregates["students_at_risk"], list), "students_at_risk should be a list"
    print(f"✓ {len(aggregates['students_at_risk'])} students identified as at-risk")
    
    # Validate avg_session_duration_vs_target
    print(f"\nAverage Session Duration:")
    print(f"  Actual: {aggregates['avg_session_duration_vs_target']['actual']:.2f} seconds")
    print(f"  Target: {aggregates['avg_session_duration_vs_target']['target']:.2f} seconds")
    assert aggregates["avg_session_duration_vs_target"]["actual"] >= 0, "Actual duration should be non-negative"
    assert aggregates["avg_session_duration_vs_target"]["target"] > 0, "Target duration should be positive"
    print("✓ Duration values are valid")
    
    print("\n" + "=" * 60)
    print("✓ ALL TESTS PASSED")
    print("=" * 60)
    
    return aggregates


def test_compute_class_aggregates_empty_list():
    """Test class aggregates with empty child_ids list."""
    print("\n" + "=" * 60)
    print("TEST: Empty Child IDs List")
    print("=" * 60)
    
    engine = AnalyticsEngine()
    
    # Compute with empty list
    aggregates = engine.compute_class_aggregates([])
    
    print("\nResults with empty child_ids:")
    print(f"  avg_accuracy_per_module: {aggregates['avg_accuracy_per_module']}")
    print(f"  sessions_completed_count: {aggregates['sessions_completed_count']}")
    print(f"  students_at_risk: {aggregates['students_at_risk']}")
    
    # Should return empty/zero values
    assert aggregates["avg_accuracy_per_module"] == {}, "Should have no module data"
    assert aggregates["sessions_completed_count"] == 0, "Should have zero sessions"
    assert aggregates["students_at_risk"] == [], "Should have no at-risk students"
    
    print("\n✓ Empty list handled correctly")
    
    return aggregates


def test_compute_class_aggregates_single_student():
    """Test class aggregates with single student."""
    print("\n" + "=" * 60)
    print("TEST: Single Student Aggregation")
    print("=" * 60)
    
    engine = AnalyticsEngine()
    
    # Use single child ID
    child_ids = ["test_child_adaptive_difficulty"]
    
    print(f"\nComputing class aggregates for single student: {child_ids[0]}")
    
    aggregates = engine.compute_class_aggregates(child_ids)
    
    print(f"\nResults:")
    print(f"  Modules tracked: {len(aggregates['avg_accuracy_per_module'])}")
    print(f"  Sessions completed: {aggregates['sessions_completed_count']}")
    print(f"  At-risk students: {len(aggregates['students_at_risk'])}")
    
    # Should work with single student
    assert aggregates["sessions_completed_count"] > 0, "Should have sessions for test child"
    
    print("\n✓ Single student aggregation works correctly")
    
    return aggregates


def test_compute_class_aggregates_nonexistent_child():
    """Test class aggregates with nonexistent child_id."""
    print("\n" + "=" * 60)
    print("TEST: Nonexistent Child ID")
    print("=" * 60)
    
    engine = AnalyticsEngine()
    
    # Use nonexistent child ID
    child_ids = ["nonexistent_child_12345"]
    
    print(f"\nComputing class aggregates for nonexistent child: {child_ids[0]}")
    
    aggregates = engine.compute_class_aggregates(child_ids)
    
    print(f"\nResults:")
    print(f"  avg_accuracy_per_module: {aggregates['avg_accuracy_per_module']}")
    print(f"  sessions_completed_count: {aggregates['sessions_completed_count']}")
    
    # Should return empty/zero values without crashing
    assert aggregates["avg_accuracy_per_module"] == {}, "Should have no module data"
    assert aggregates["sessions_completed_count"] == 0, "Should have zero sessions"
    
    print("\n✓ Nonexistent child handled gracefully")
    
    return aggregates


def test_compute_class_aggregates_validation():
    """Test that all validation rules are enforced."""
    print("\n" + "=" * 60)
    print("TEST: Validation Rules")
    print("=" * 60)
    
    engine = AnalyticsEngine()
    
    # Use real child IDs
    child_ids = ["test_child_adaptive_difficulty", "aanya_age6"]
    
    aggregates = engine.compute_class_aggregates(child_ids)
    
    print("\nValidating postconditions...")
    
    # Check all accuracy values are in [0.0, 1.0]
    for module, acc in aggregates["avg_accuracy_per_module"].items():
        assert 0.0 <= acc <= 1.0, f"Module {module} accuracy out of bounds: {acc}"
    print("✓ All module accuracies in [0.0, 1.0]")
    
    for week_acc in aggregates["avg_accuracy_per_week"]:
        assert 0.0 <= week_acc <= 1.0, f"Weekly accuracy out of bounds: {week_acc}"
    print("✓ All weekly accuracies in [0.0, 1.0]")
    
    # Check trend is valid
    assert aggregates["sessions_completed_trend"] in ["increasing", "decreasing", "stable"], \
        f"Invalid trend: {aggregates['sessions_completed_trend']}"
    print(f"✓ Trend is valid: {aggregates['sessions_completed_trend']}")
    
    # Check students_at_risk is a list
    assert isinstance(aggregates["students_at_risk"], list), "students_at_risk must be a list"
    print(f"✓ students_at_risk is a list with {len(aggregates['students_at_risk'])} entries")
    
    # Check duration values
    assert aggregates["avg_session_duration_vs_target"]["actual"] >= 0, "Actual duration must be non-negative"
    assert aggregates["avg_session_duration_vs_target"]["target"] > 0, "Target duration must be positive"
    print("✓ Duration values are valid")
    
    print("\n✓ ALL VALIDATION RULES PASSED")
    
    return aggregates


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TASK 4.2: compute_class_aggregates() Implementation Tests")
    print("=" * 60)
    
    try:
        # Run all tests
        test_compute_class_aggregates_basic()
        test_compute_class_aggregates_empty_list()
        test_compute_class_aggregates_single_student()
        test_compute_class_aggregates_nonexistent_child()
        test_compute_class_aggregates_validation()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED SUCCESSFULLY")
        print("=" * 60)
        print("\nTask 4.2 Implementation Complete!")
        print("\nNext steps:")
        print("  1. Proceed to Task 4.3: Write integration tests for predictive signals")
        print("  2. Continue with Task 5: Checkpoint - Ensure analytics engine tests pass")
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
