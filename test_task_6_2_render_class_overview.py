"""
Test Task 6.2: render_class_overview() Implementation
======================================================
Validates that the class overview rendering works correctly with matplotlib.
"""

import os
import sys
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.teacher_dashboard import TeacherDashboard
from analytics.session_analytics import SessionAnalytics
from analytics.analytics_engine import AnalyticsEngine


def test_render_class_overview_basic():
    """Test basic class overview rendering with sample data."""
    print("\n" + "=" * 60)
    print("TEST: Basic Class Overview Rendering")
    print("=" * 60)
    
    # Initialize components
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Create sample class_overview data
    class_overview_data = {
        "avg_accuracy_per_module": {
            "ball_tracking": 0.78,
            "reading": 0.82,
            "grab_sort": 0.55,
            "empathy_training": 0.90
        },
        "avg_accuracy_per_week": [0.75, 0.78, 0.80, 0.82],
        "sessions_completed_count": 45,
        "sessions_completed_trend": "increasing",
        "students_at_risk": ["child_001", "child_003"],
        "avg_session_duration_vs_target": {
            "actual": 270.0,
            "target": 300.0
        }
    }
    
    print("\nRendering class overview with sample data...")
    print(f"  Modules: {len(class_overview_data['avg_accuracy_per_module'])}")
    print(f"  Sessions: {class_overview_data['sessions_completed_count']}")
    print(f"  At-risk students: {len(class_overview_data['students_at_risk'])}")
    
    # Create figure and axes
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Render class overview
    try:
        dashboard.render_class_overview(ax, class_overview_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    # Save to file for visual inspection
    output_path = "test_class_overview_basic.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    # Verify file was created
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    assert os.path.getsize(output_path) > 1000, "Output file is too small"
    
    print(f"✓ Output saved to: {output_path}")
    print(f"✓ File size: {os.path.getsize(output_path)} bytes")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_class_overview_minimal_data():
    """Test class overview rendering with minimal data."""
    print("\n" + "=" * 60)
    print("TEST: Minimal Data Rendering")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Minimal data
    class_overview_data = {
        "avg_accuracy_per_module": {
            "ball_tracking": 0.65
        },
        "avg_accuracy_per_week": [0.60, 0.62, 0.65, 0.68],
        "sessions_completed_count": 5,
        "sessions_completed_trend": "stable",
        "students_at_risk": [],
        "avg_session_duration_vs_target": {
            "actual": 180.0,
            "target": 300.0
        }
    }
    
    print("\nRendering with minimal data...")
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    try:
        dashboard.render_class_overview(ax, class_overview_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_class_overview_minimal.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_class_overview_color_coding():
    """Test that color coding works correctly (green/red/yellow)."""
    print("\n" + "=" * 60)
    print("TEST: Color Coding Validation")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Data with different accuracy levels to test color coding
    class_overview_data = {
        "avg_accuracy_per_module": {
            "high_accuracy": 0.85,      # Should be green (>75%)
            "medium_accuracy": 0.70,    # Should be yellow (60-75%)
            "low_accuracy": 0.45        # Should be red (<60%)
        },
        "avg_accuracy_per_week": [0.50, 0.60, 0.70, 0.80],  # Increasing trend
        "sessions_completed_count": 30,
        "sessions_completed_trend": "increasing",
        "students_at_risk": ["child_low"],
        "avg_session_duration_vs_target": {
            "actual": 250.0,
            "target": 300.0
        }
    }
    
    print("\nTesting color coding:")
    print("  High accuracy (0.85) → Should be GREEN")
    print("  Medium accuracy (0.70) → Should be YELLOW")
    print("  Low accuracy (0.45) → Should be RED")
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    try:
        dashboard.render_class_overview(ax, class_overview_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_class_overview_colors.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    print("✓ Visual inspection required to verify colors")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_class_overview_trend_arrows():
    """Test trend arrow indicators for different trends."""
    print("\n" + "=" * 60)
    print("TEST: Trend Arrow Indicators")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Test increasing trend
    print("\nTest 1: Increasing trend")
    data_increasing = {
        "avg_accuracy_per_module": {"module1": 0.75},
        "avg_accuracy_per_week": [0.60, 0.70, 0.80, 0.90],  # Clear increase
        "sessions_completed_count": 20,
        "sessions_completed_trend": "increasing",
        "students_at_risk": [],
        "avg_session_duration_vs_target": {"actual": 300.0, "target": 300.0}
    }
    
    fig, ax = plt.subplots(figsize=(12, 8))
    dashboard.render_class_overview(ax, data_increasing)
    plt.savefig("test_class_overview_trend_up.png", dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Increasing trend rendered (should show ↑)")
    
    # Test decreasing trend
    print("\nTest 2: Decreasing trend")
    data_decreasing = {
        "avg_accuracy_per_module": {"module1": 0.75},
        "avg_accuracy_per_week": [0.90, 0.80, 0.70, 0.60],  # Clear decrease
        "sessions_completed_count": 20,
        "sessions_completed_trend": "decreasing",
        "students_at_risk": ["child1"],
        "avg_session_duration_vs_target": {"actual": 300.0, "target": 300.0}
    }
    
    fig, ax = plt.subplots(figsize=(12, 8))
    dashboard.render_class_overview(ax, data_decreasing)
    plt.savefig("test_class_overview_trend_down.png", dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Decreasing trend rendered (should show ↓)")
    
    # Test stable trend
    print("\nTest 3: Stable trend")
    data_stable = {
        "avg_accuracy_per_module": {"module1": 0.75},
        "avg_accuracy_per_week": [0.75, 0.76, 0.74, 0.75],  # Stable
        "sessions_completed_count": 20,
        "sessions_completed_trend": "stable",
        "students_at_risk": [],
        "avg_session_duration_vs_target": {"actual": 300.0, "target": 300.0}
    }
    
    fig, ax = plt.subplots(figsize=(12, 8))
    dashboard.render_class_overview(ax, data_stable)
    plt.savefig("test_class_overview_trend_stable.png", dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Stable trend rendered (should show →)")
    
    print("\n" + "=" * 60)
    print("✓ ALL TREND TESTS PASSED")
    print("=" * 60)


def test_render_class_overview_empty_data():
    """Test rendering with empty/missing data."""
    print("\n" + "=" * 60)
    print("TEST: Empty Data Handling")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Empty data
    class_overview_data = {
        "avg_accuracy_per_module": {},
        "avg_accuracy_per_week": [],
        "sessions_completed_count": 0,
        "sessions_completed_trend": "stable",
        "students_at_risk": [],
        "avg_session_duration_vs_target": {}
    }
    
    print("\nRendering with empty data...")
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    try:
        dashboard.render_class_overview(ax, class_overview_data)
        print("✓ Rendering completed without errors (graceful handling)")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_class_overview_empty.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_class_overview_real_data():
    """Test rendering with real aggregated class data."""
    print("\n" + "=" * 60)
    print("TEST: Real Class Data Rendering")
    print("=" * 60)
    
    # Initialize components
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Use real child IDs
    child_ids = ["test_child_adaptive_difficulty", "aanya_age6"]
    
    print(f"\nComputing class aggregates for: {child_ids}")
    
    # Get real class aggregates
    aggregates = engine.compute_class_aggregates(child_ids)
    
    print(f"\nClass aggregates computed:")
    print(f"  Modules: {len(aggregates['avg_accuracy_per_module'])}")
    print(f"  Sessions: {aggregates['sessions_completed_count']}")
    print(f"  At-risk: {len(aggregates['students_at_risk'])}")
    
    # Transform to class_overview format
    class_overview_data = {
        "avg_accuracy_per_module": aggregates["avg_accuracy_per_module"],
        "avg_accuracy_per_week": aggregates["avg_accuracy_per_week"],
        "sessions_completed_count": aggregates["sessions_completed_count"],
        "sessions_completed_trend": aggregates["sessions_completed_trend"],
        "students_at_risk": aggregates["students_at_risk"],
        "avg_session_duration_vs_target": aggregates["avg_session_duration_vs_target"]
    }
    
    print("\nRendering class overview with real data...")
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    try:
        dashboard.render_class_overview(ax, class_overview_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    output_path = "test_class_overview_real_data.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    assert os.path.getsize(output_path) > 1000, "Output file is too small"
    
    print(f"✓ Output saved to: {output_path}")
    print(f"✓ File size: {os.path.getsize(output_path)} bytes")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TASK 6.2: render_class_overview() Implementation Tests")
    print("=" * 60)
    
    try:
        # Run all tests
        test_render_class_overview_basic()
        test_render_class_overview_minimal_data()
        test_render_class_overview_color_coding()
        test_render_class_overview_trend_arrows()
        test_render_class_overview_empty_data()
        test_render_class_overview_real_data()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED SUCCESSFULLY")
        print("=" * 60)
        print("\nTask 6.2 Implementation Complete!")
        print("\nGenerated test outputs:")
        print("  - test_class_overview_basic.png")
        print("  - test_class_overview_minimal.png")
        print("  - test_class_overview_colors.png")
        print("  - test_class_overview_trend_up.png")
        print("  - test_class_overview_trend_down.png")
        print("  - test_class_overview_trend_stable.png")
        print("  - test_class_overview_empty.png")
        print("  - test_class_overview_real_data.png")
        print("\nNext steps:")
        print("  1. Review generated PNG files for visual correctness")
        print("  2. Proceed to Task 6.3: Implement render_module_performance() method")
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
