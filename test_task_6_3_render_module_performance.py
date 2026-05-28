"""
Test Task 6.3: render_module_performance() Implementation
==========================================================
Validates that the module performance rendering works correctly with matplotlib.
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


def test_render_module_performance_basic():
    """Test basic module performance rendering with sample data."""
    print("\n" + "=" * 60)
    print("TEST: Basic Module Performance Rendering")
    print("=" * 60)
    
    # Initialize components
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Create sample module_performance data
    module_performance_data = {
        "accuracy_heatmap": {
            "ball_tracking": [0.85, 0.78, 0.92, 0.65],  # 4 students
            "reading": [0.90, 0.85, 0.88, 0.92],
            "grab_sort": [0.55, 0.60, 0.45, 0.70],
            "empathy_training": [0.95, 0.88, 0.90, 0.85]
        },
        "avg_time_to_answer": {
            "ball_tracking": {"student1": 3.2, "student2": 2.8, "student3": 4.1, "student4": 5.2},
            "reading": {"student1": 4.5, "student2": 3.9, "student3": 5.1, "student4": 4.2},
            "grab_sort": {"student1": 6.8, "student2": 7.2, "student3": 8.5, "student4": 6.1},
            "empathy_training": {"student1": 2.5, "student2": 2.1, "student3": 2.8, "student4": 2.3}
        },
        "difficulty_reached": {
            "ball_tracking": {"easy": 0.3, "medium": 0.5, "hard": 0.2},
            "reading": {"easy": 0.2, "medium": 0.4, "hard": 0.4},
            "grab_sort": {"easy": 0.5, "medium": 0.4, "hard": 0.1}
        }
    }
    
    print("\nRendering module performance with sample data...")
    print(f"  Modules: {len(module_performance_data['accuracy_heatmap'])}")
    print(f"  Students per module: {len(module_performance_data['accuracy_heatmap']['ball_tracking'])}")
    
    # Create figure and axes
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Render module performance
    try:
        dashboard.render_module_performance(ax, module_performance_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    # Save to file for visual inspection
    output_path = "test_module_performance_basic.png"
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


def test_render_module_performance_color_gradient():
    """Test that color gradient works correctly (green-yellow-red)."""
    print("\n" + "=" * 60)
    print("TEST: Color Gradient Validation")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Data with different accuracy levels to test color gradient
    module_performance_data = {
        "accuracy_heatmap": {
            "high_accuracy": [0.95, 0.85, 0.80],      # Green (>75%)
            "medium_accuracy": [0.70, 0.65, 0.62],    # Yellow (60-75%)
            "low_accuracy": [0.55, 0.45, 0.35]        # Red (<60%)
        },
        "avg_time_to_answer": {
            "high_accuracy": {"s1": 2.5, "s2": 3.0, "s3": 3.5},
            "medium_accuracy": {"s1": 5.0, "s2": 5.5, "s3": 6.0},
            "low_accuracy": {"s1": 8.0, "s2": 9.0, "s3": 10.0}
        },
        "difficulty_reached": {
            "high_accuracy": {"easy": 0.2, "medium": 0.3, "hard": 0.5},
            "medium_accuracy": {"easy": 0.4, "medium": 0.4, "hard": 0.2},
            "low_accuracy": {"easy": 0.6, "medium": 0.3, "hard": 0.1}
        }
    }
    
    print("\nTesting color gradient:")
    print("  High accuracy (>75%) → Should be GREEN")
    print("  Medium accuracy (60-75%) → Should be YELLOW")
    print("  Low accuracy (<60%) → Should be RED")
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    try:
        dashboard.render_module_performance(ax, module_performance_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_module_performance_colors.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    print("✓ Visual inspection required to verify color gradient")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_module_performance_minimal_data():
    """Test module performance rendering with minimal data."""
    print("\n" + "=" * 60)
    print("TEST: Minimal Data Rendering")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Minimal data - single module, single student
    module_performance_data = {
        "accuracy_heatmap": {
            "ball_tracking": [0.75]
        },
        "avg_time_to_answer": {
            "ball_tracking": {"student1": 4.0}
        },
        "difficulty_reached": {
            "ball_tracking": {"easy": 0.5, "medium": 0.3, "hard": 0.2}
        }
    }
    
    print("\nRendering with minimal data (1 module, 1 student)...")
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    try:
        dashboard.render_module_performance(ax, module_performance_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_module_performance_minimal.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_module_performance_empty_data():
    """Test rendering with empty/missing data."""
    print("\n" + "=" * 60)
    print("TEST: Empty Data Handling")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Empty data
    module_performance_data = {
        "accuracy_heatmap": {},
        "avg_time_to_answer": {},
        "difficulty_reached": {}
    }
    
    print("\nRendering with empty data...")
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    try:
        dashboard.render_module_performance(ax, module_performance_data)
        print("✓ Rendering completed without errors (graceful handling)")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_module_performance_empty.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    print("✓ Should display 'No module performance data available' message")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_module_performance_partial_data():
    """Test rendering with partial data (some fields missing)."""
    print("\n" + "=" * 60)
    print("TEST: Partial Data Rendering")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Test 1: Only heatmap data
    print("\nTest 1: Only accuracy heatmap")
    module_performance_data = {
        "accuracy_heatmap": {
            "ball_tracking": [0.85, 0.78],
            "reading": [0.90, 0.85]
        },
        "avg_time_to_answer": {},
        "difficulty_reached": {}
    }
    
    fig, ax = plt.subplots(figsize=(14, 10))
    dashboard.render_module_performance(ax, module_performance_data)
    plt.savefig("test_module_performance_heatmap_only.png", dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Heatmap-only rendering completed")
    
    # Test 2: Only time data
    print("\nTest 2: Only time to answer")
    module_performance_data = {
        "accuracy_heatmap": {},
        "avg_time_to_answer": {
            "ball_tracking": {"s1": 3.2, "s2": 2.8},
            "reading": {"s1": 4.5, "s2": 3.9}
        },
        "difficulty_reached": {}
    }
    
    fig, ax = plt.subplots(figsize=(14, 10))
    dashboard.render_module_performance(ax, module_performance_data)
    plt.savefig("test_module_performance_time_only.png", dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Time-only rendering completed")
    
    # Test 3: Only difficulty data
    print("\nTest 3: Only difficulty distribution")
    module_performance_data = {
        "accuracy_heatmap": {},
        "avg_time_to_answer": {},
        "difficulty_reached": {
            "ball_tracking": {"easy": 0.3, "medium": 0.5, "hard": 0.2}
        }
    }
    
    fig, ax = plt.subplots(figsize=(14, 10))
    dashboard.render_module_performance(ax, module_performance_data)
    plt.savefig("test_module_performance_difficulty_only.png", dpi=150, bbox_inches='tight')
    plt.close(fig)
    print("✓ Difficulty-only rendering completed")
    
    print("\n" + "=" * 60)
    print("✓ ALL PARTIAL DATA TESTS PASSED")
    print("=" * 60)


def test_render_module_performance_many_modules():
    """Test rendering with many modules (stress test)."""
    print("\n" + "=" * 60)
    print("TEST: Many Modules Stress Test")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Create data for 7 modules (all game modules)
    modules = [
        "ball_tracking", "reading", "grab_sort", "empathy_training",
        "whos_that", "pose_matching", "memory_game"
    ]
    
    module_performance_data = {
        "accuracy_heatmap": {},
        "avg_time_to_answer": {},
        "difficulty_reached": {}
    }
    
    # Generate data for each module
    import random
    random.seed(42)  # For reproducibility
    
    for module in modules:
        # 5 students per module
        module_performance_data["accuracy_heatmap"][module] = [
            random.uniform(0.4, 0.95) for _ in range(5)
        ]
        
        module_performance_data["avg_time_to_answer"][module] = {
            f"student{i}": random.uniform(2.0, 8.0) for i in range(1, 6)
        }
        
        # Random difficulty distribution
        easy = random.uniform(0.2, 0.5)
        medium = random.uniform(0.2, 0.5)
        hard = 1.0 - easy - medium
        module_performance_data["difficulty_reached"][module] = {
            "easy": easy, "medium": medium, "hard": hard
        }
    
    print(f"\nRendering with {len(modules)} modules, 5 students each...")
    
    fig, ax = plt.subplots(figsize=(16, 12))
    
    try:
        dashboard.render_module_performance(ax, module_performance_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    output_path = "test_module_performance_many_modules.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


def test_render_module_performance_time_color_coding():
    """Test that time-to-answer color coding works correctly."""
    print("\n" + "=" * 60)
    print("TEST: Time-to-Answer Color Coding")
    print("=" * 60)
    
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Data with different time ranges
    module_performance_data = {
        "accuracy_heatmap": {
            "fast_module": [0.85],
            "medium_module": [0.75],
            "slow_module": [0.65]
        },
        "avg_time_to_answer": {
            "fast_module": {"s1": 2.0},      # <3s = Green
            "medium_module": {"s1": 5.0},    # 3-6s = Yellow
            "slow_module": {"s1": 8.0}       # >6s = Red
        },
        "difficulty_reached": {}
    }
    
    print("\nTesting time color coding:")
    print("  Fast (<3s) → Should be GREEN")
    print("  Medium (3-6s) → Should be YELLOW")
    print("  Slow (>6s) → Should be RED")
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    try:
        dashboard.render_module_performance(ax, module_performance_data)
        print("✓ Rendering completed without errors")
    except Exception as e:
        print(f"✗ Rendering failed: {e}")
        raise
    
    output_path = "test_module_performance_time_colors.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    
    assert os.path.exists(output_path), f"Output file not created: {output_path}"
    print(f"✓ Output saved to: {output_path}")
    print("✓ Visual inspection required to verify time color coding")
    
    print("\n" + "=" * 60)
    print("✓ TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TASK 6.3: render_module_performance() Implementation Tests")
    print("=" * 60)
    
    try:
        # Run all tests
        test_render_module_performance_basic()
        test_render_module_performance_color_gradient()
        test_render_module_performance_minimal_data()
        test_render_module_performance_empty_data()
        test_render_module_performance_partial_data()
        test_render_module_performance_many_modules()
        test_render_module_performance_time_color_coding()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED SUCCESSFULLY")
        print("=" * 60)
        print("\nTask 6.3 Implementation Complete!")
        print("\nGenerated test outputs:")
        print("  - test_module_performance_basic.png")
        print("  - test_module_performance_colors.png")
        print("  - test_module_performance_minimal.png")
        print("  - test_module_performance_empty.png")
        print("  - test_module_performance_heatmap_only.png")
        print("  - test_module_performance_time_only.png")
        print("  - test_module_performance_difficulty_only.png")
        print("  - test_module_performance_many_modules.png")
        print("  - test_module_performance_time_colors.png")
        print("\nNext steps:")
        print("  1. Review generated PNG files for visual correctness")
        print("  2. Verify heatmap color gradient (green-yellow-red)")
        print("  3. Verify time-to-answer bar colors")
        print("  4. Verify difficulty distribution stacked bar")
        print("  5. Proceed to Task 6.4: Implement render_module_specific_signals() method")
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
