"""
Visual Demo: Task 6.4 Module-Specific Signals Rendering
========================================================
Creates a comprehensive visual demonstration of all three signal types.
"""

import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.teacher_dashboard import TeacherDashboard
from analytics.session_analytics import SessionAnalytics
from analytics.analytics_engine import AnalyticsEngine


def create_comprehensive_demo():
    """Create a comprehensive visual demo showing all features."""
    print("\n" + "="*70)
    print("Creating Comprehensive Visual Demo")
    print("="*70)
    
    # Create realistic test data
    data = {
        "emotion_confusion_matrix": {
            "worried": {"scared": 8, "sad": 5, "anxious": 3},
            "happy": {"excited": 6, "joyful": 2},
            "angry": {"frustrated": 7, "mad": 4},
            "surprised": {"shocked": 3, "amazed": 1}
        },
        "clue_dependency": {
            "avg_clues_per_riddle": 1.8,
            "high_dependency_students": ["child_001", "child_002"]
        },
        "wrong_bin_map": {
            "apple→vehicles": 8,
            "car→fruits": 6,
            "banana→animals": 5,
            "dog→vegetables": 7,
            "cat→fruits": 4,
            "orange→animals": 3,
            "truck→fruits": 2,
            "grape→vehicles": 1
        }
    }
    
    # Create dashboard instance
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Create figure with title
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle('Teacher Dashboard - Tier 3: Module-Specific Signals', 
                 fontsize=16, fontweight='bold', y=0.98)
    
    # Add subtitle with explanation
    fig.text(0.5, 0.94, 
             'Detailed insights from module-specific learning patterns',
             ha='center', fontsize=11, style='italic', color='gray')
    
    # Create main axes for rendering
    ax = fig.add_subplot(111)
    
    # Render module-specific signals
    dashboard.render_module_specific_signals(ax, data)
    
    # Add footer with legend
    footer_text = (
        "Left: Emotion Confusion Matrix shows which emotions students confuse (Empathy Training)\n"
        "Center: Clue Dependency shows how many clues students need per riddle (Who's That)\n"
        "Right: Wrong Bin Patterns show common sorting mistakes (Grab & Sort)"
    )
    fig.text(0.5, 0.02, footer_text,
             ha='center', fontsize=8, color='gray',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
    
    # Save to file
    output_path = "DEMO_task_6_4_comprehensive.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Comprehensive demo created")
    print(f"✓ Output saved to: {output_path}")
    print(f"✓ File size: {os.path.getsize(output_path)} bytes")
    print("\nVisualization Features:")
    print("  • Emotion Confusion Matrix:")
    print("    - Red gradient heatmap (darker = more confusions)")
    print("    - Shows top 8 confusion patterns")
    print("    - Displays count for each pattern")
    print("  • Clue Dependency Quadrant:")
    print("    - Three zones: Low (green), Medium (yellow), High (red)")
    print("    - Blue triangle marker shows average clues per riddle")
    print("    - Lists number of students needing help")
    print("  • Wrong Bin Map:")
    print("    - Horizontal bar chart (red/orange/yellow gradient)")
    print("    - Shows top 8 sorting errors")
    print("    - Displays error count for each pattern")


def create_comparison_demo():
    """Create a comparison showing different data scenarios."""
    print("\n" + "="*70)
    print("Creating Comparison Demo (Empty vs Partial vs Full)")
    print("="*70)
    
    # Create dashboard instance
    analytics = SessionAnalytics()
    engine = AnalyticsEngine()
    dashboard = TeacherDashboard(analytics, engine)
    
    # Create figure with 3 subplots
    fig, axes = plt.subplots(3, 1, figsize=(14, 18))
    fig.suptitle('Module-Specific Signals: Data Scenarios Comparison', 
                 fontsize=16, fontweight='bold')
    
    # Scenario 1: Empty data
    data_empty = {
        "emotion_confusion_matrix": {},
        "clue_dependency": {},
        "wrong_bin_map": {}
    }
    axes[0].set_title('Scenario 1: No Data Available', fontsize=12, fontweight='bold', pad=20)
    dashboard.render_module_specific_signals(axes[0], data_empty)
    
    # Scenario 2: Partial data (only emotion confusion)
    data_partial = {
        "emotion_confusion_matrix": {
            "worried": {"scared": 5, "sad": 2}
        },
        "clue_dependency": {},
        "wrong_bin_map": {}
    }
    axes[1].set_title('Scenario 2: Partial Data (Emotion Confusion Only)', 
                     fontsize=12, fontweight='bold', pad=20)
    dashboard.render_module_specific_signals(axes[1], data_partial)
    
    # Scenario 3: Full data
    data_full = {
        "emotion_confusion_matrix": {
            "worried": {"scared": 8, "sad": 5},
            "happy": {"excited": 6}
        },
        "clue_dependency": {
            "avg_clues_per_riddle": 1.8,
            "high_dependency_students": ["child_001"]
        },
        "wrong_bin_map": {
            "apple→vehicles": 8,
            "car→fruits": 6
        }
    }
    axes[2].set_title('Scenario 3: Full Data (All Signals Present)', 
                     fontsize=12, fontweight='bold', pad=20)
    dashboard.render_module_specific_signals(axes[2], data_full)
    
    # Save to file
    output_path = "DEMO_task_6_4_comparison.png"
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✓ Comparison demo created")
    print(f"✓ Output saved to: {output_path}")
    print(f"✓ File size: {os.path.getsize(output_path)} bytes")


def main():
    """Run all demos."""
    print("\n" + "="*70)
    print("TASK 6.4: Visual Demonstration")
    print("="*70)
    
    create_comprehensive_demo()
    create_comparison_demo()
    
    print("\n" + "="*70)
    print("VISUAL DEMOS COMPLETE ✓")
    print("="*70)
    print("\nGenerated Files:")
    print("  1. DEMO_task_6_4_comprehensive.png - Full feature showcase")
    print("  2. DEMO_task_6_4_comparison.png - Data scenario comparison")
    print("\nThese visualizations demonstrate:")
    print("  ✓ Emotion confusion matrix with gradient heatmap")
    print("  ✓ Clue dependency quadrant visualization")
    print("  ✓ Wrong bin map bar chart")
    print("  ✓ Graceful handling of empty/partial data")
    print("  ✓ Professional teacher-friendly styling")


if __name__ == "__main__":
    main()
