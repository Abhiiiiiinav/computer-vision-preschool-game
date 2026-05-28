"""
Example: Extract Module-Specific Signals
=========================================
This script demonstrates how to extract module-specific signals
(emotion confusion, clue dependency, wrong bin patterns) from session data.
"""

from analytics.session_analytics import SessionAnalytics

# Example: Extract all module-specific signals
print("Example: Extract module-specific signals")
print("=" * 60)

# Replace with actual child_id from your system
child_id = "e287d0ac"  # Example child_id

# Create analytics instance
analytics = SessionAnalytics()

# Get pattern metrics (includes all module-specific signals)
pattern_metrics = analytics.get_pattern_metrics(child_id)

print(f"\nModule-Specific Signals for child_id: {child_id}")
print("-" * 60)

# 1. Emotion Confusion Matrix (Empathy Training)
print("\n1. Emotion Confusion Matrix (Empathy Training):")
emotion_confusion = pattern_metrics.get("emotion_confusion_matrix", {})

if emotion_confusion:
    print("   Confusions detected:")
    for shown, confused_with in emotion_confusion.items():
        for chosen, count in confused_with.items():
            print(f"     {shown} → {chosen}: {count} times")
else:
    print("   No confusion data (or all correct!)")

# 2. Clue Dependency (Who's That)
print("\n2. Clue Dependency Score (Who's That):")
clue_dependency = pattern_metrics.get("clue_dependency", {})

if clue_dependency:
    avg_clues = clue_dependency.get("avg_clues_per_riddle", 0)
    high_dep_students = clue_dependency.get("high_dependency_students", [])
    
    print(f"   Average clues per riddle: {avg_clues:.2f}")
    
    if avg_clues < 1.0:
        print("   Assessment: Excellent deductive reasoning! 🌟")
    elif avg_clues < 2.0:
        print("   Assessment: Good logical thinking 👍")
    else:
        print("   Assessment: Needs practice with deduction 📚")
    
    if high_dep_students:
        print(f"   High dependency students: {len(high_dep_students)}")
else:
    print("   No clue dependency data")

# 3. Wrong Bin Patterns (Grab & Sort)
print("\n3. Wrong Bin Patterns (Grab & Sort):")
wrong_bins = pattern_metrics.get("wrong_category_pattern", {})

if wrong_bins:
    print("   Common categorization errors:")
    # Sort by count (highest first)
    sorted_errors = sorted(wrong_bins.items(), key=lambda x: x[1], reverse=True)
    
    for error_pattern, count in sorted_errors[:5]:  # Top 5 errors
        print(f"     {error_pattern}: {count} times")
    
    # Provide teaching suggestions
    print("\n   Teaching suggestions:")
    for error_pattern, count in sorted_errors[:3]:
        if "→" in error_pattern:
            item, wrong_bin = error_pattern.split("→")
            print(f"     - Review what makes {item.strip()} different from {wrong_bin.strip()}")
else:
    print("   No wrong bin data (or perfect sorting!)")

print("\n" + "=" * 60)
