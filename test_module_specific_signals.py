"""
Test: Module-Specific Signal Extraction
========================================
Tests extraction of emotion confusion matrix, clue dependency, and wrong bin patterns
from session data with module_extras.
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from analytics.session_analytics import SessionAnalytics


def test_module_specific_signals():
    """Test extraction of all module-specific signals."""
    print("\n" + "=" * 70)
    print("TEST: Module-Specific Signal Extraction")
    print("=" * 70)
    
    # Use a child_id that has session data
    test_child_id = "e287d0ac"  # Replace with actual child_id
    
    print(f"\nTest child_id: {test_child_id}")
    
    # Create analytics instance
    analytics = SessionAnalytics()
    
    # Get pattern metrics
    print("\n[1/3] Extracting pattern metrics...")
    pattern_metrics = analytics.get_pattern_metrics(test_child_id)
    
    # Test 1: Emotion Confusion Matrix
    print("\n[2/3] Testing Emotion Confusion Matrix (Empathy Training)...")
    emotion_confusion = pattern_metrics.get("emotion_confusion_matrix", {})
    
    if emotion_confusion:
        print(f"✓ Emotion confusion matrix extracted: {len(emotion_confusion)} emotions")
        
        # Verify structure
        for shown, confused_with in emotion_confusion.items():
            print(f"  {shown}:")
            for chosen, count in confused_with.items():
                print(f"    → {chosen}: {count} times")
                
                # Validate: shown != chosen (only mismatches)
                if shown == chosen:
                    print(f"    ✗ ERROR: Confusion matrix contains match (shown == chosen)")
                    return False
                
                # Validate: count > 0
                if count <= 0:
                    print(f"    ✗ ERROR: Count is not positive: {count}")
                    return False
        
        print("✓ Emotion confusion matrix structure is valid")
    else:
        print("  No emotion confusion data (or all correct)")
    
    # Test 2: Clue Dependency
    print("\n[3/3] Testing Clue Dependency (Who's That)...")
    clue_dependency = pattern_metrics.get("clue_dependency", {})
    
    if clue_dependency:
        avg_clues = clue_dependency.get("avg_clues_per_riddle", 0)
        high_dep_students = clue_dependency.get("high_dependency_students", [])
        
        print(f"✓ Clue dependency extracted:")
        print(f"  Average clues per riddle: {avg_clues:.2f}")
        print(f"  High dependency students: {len(high_dep_students)}")
        
        # Validate: avg_clues >= 0
        if avg_clues < 0:
            print(f"  ✗ ERROR: Average clues is negative: {avg_clues}")
            return False
        
        print("✓ Clue dependency structure is valid")
    else:
        print("  No clue dependency data")
    
    # Test 3: Wrong Bin Patterns
    print("\n[4/3] Testing Wrong Bin Patterns (Grab & Sort)...")
    wrong_bins = pattern_metrics.get("wrong_category_pattern", {})
    
    if wrong_bins:
        print(f"✓ Wrong bin patterns extracted: {len(wrong_bins)} error types")
        
        # Display top 5 errors
        sorted_errors = sorted(wrong_bins.items(), key=lambda x: x[1], reverse=True)
        for error_pattern, count in sorted_errors[:5]:
            print(f"  {error_pattern}: {count} times")
            
            # Validate: count > 0
            if count <= 0:
                print(f"  ✗ ERROR: Count is not positive: {count}")
                return False
        
        print("✓ Wrong bin patterns structure is valid")
    else:
        print("  No wrong bin data (or perfect sorting)")
    
    # Summary
    print("\n" + "=" * 70)
    print("✓ ALL MODULE-SPECIFIC SIGNAL TESTS PASSED")
    print("=" * 70)
    
    return True


if __name__ == "__main__":
    try:
        success = test_module_specific_signals()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED WITH EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
