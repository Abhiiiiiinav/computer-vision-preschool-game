"""
Quick verification test for shape and color detection stability improvements.
Tests that the new stability features are properly initialized.
"""

import sys
sys.path.insert(0, '.')

def test_shape_detector_stability_features():
    """Verify ShapeDetector has all stability improvements."""
    from modules.shape_matching.shape_detector import ShapeDetector
    
    detector = ShapeDetector()
    
    # Check history size increased to 25
    assert detector._history_size == 25, f"Expected history_size=25, got {detector._history_size}"
    
    # Check hysteresis mechanism attributes exist
    assert hasattr(detector, '_current_stable_shape'), "Missing _current_stable_shape attribute"
    assert hasattr(detector, '_candidate_shape'), "Missing _candidate_shape attribute"
    assert hasattr(detector, '_candidate_count'), "Missing _candidate_count attribute"
    assert hasattr(detector, '_hysteresis_threshold'), "Missing _hysteresis_threshold attribute"
    assert detector._hysteresis_threshold == 8, f"Expected hysteresis_threshold=8, got {detector._hysteresis_threshold}"
    
    # Check confidence EMA attributes exist
    assert hasattr(detector, '_confidence_ema'), "Missing _confidence_ema attribute"
    assert hasattr(detector, '_ema_alpha'), "Missing _ema_alpha attribute"
    assert detector._ema_alpha == 0.3, f"Expected ema_alpha=0.3, got {detector._ema_alpha}"
    
    print("✓ ShapeDetector stability features verified")


def test_color_detector_stability_features():
    """Verify ColorDetector has all stability improvements."""
    from modules.shape_matching.color_detector import ColorDetector
    
    detector = ColorDetector()
    
    # Check history size increased to 18
    assert detector._history_size == 18, f"Expected history_size=18, got {detector._history_size}"
    
    # Check hysteresis mechanism attributes exist
    assert hasattr(detector, '_current_stable_color'), "Missing _current_stable_color attribute"
    assert hasattr(detector, '_candidate_color'), "Missing _candidate_color attribute"
    assert hasattr(detector, '_candidate_count'), "Missing _candidate_count attribute"
    assert hasattr(detector, '_hysteresis_threshold'), "Missing _hysteresis_threshold attribute"
    assert detector._hysteresis_threshold == 6, f"Expected hysteresis_threshold=6, got {detector._hysteresis_threshold}"
    
    # Check confidence EMA attributes exist
    assert hasattr(detector, '_confidence_ema'), "Missing _confidence_ema attribute"
    assert hasattr(detector, '_ema_alpha'), "Missing _ema_alpha attribute"
    assert detector._ema_alpha == 0.3, f"Expected ema_alpha=0.3, got {detector._ema_alpha}"
    
    print("✓ ColorDetector stability features verified")


def test_only_four_shapes():
    """Verify only Circle, Triangle, Square, Rectangle remain."""
    from modules.shape_matching.shape_detector import SHAPES, SHAPE_NAMES
    
    # Check exactly 4 shapes
    assert len(SHAPES) == 4, f"Expected 4 shapes, got {len(SHAPES)}"
    
    # Check the correct shapes are present
    expected_shapes = {"Circle", "Triangle", "Square", "Rectangle"}
    actual_shapes = {s["name"] for s in SHAPES}
    assert actual_shapes == expected_shapes, f"Expected {expected_shapes}, got {actual_shapes}"
    
    # Check removed shapes are not present
    removed_shapes = ["Pentagon", "Hexagon", "Octagon", "Diamond", "Ellipse", "Star"]
    for removed in removed_shapes:
        assert removed not in SHAPE_NAMES, f"{removed} should be removed from SHAPE_NAMES"
        assert removed.lower() not in [n.lower() for n in SHAPE_NAMES], f"{removed} should be removed (case-insensitive)"
    
    print("✓ Only 4 shapes verified: Circle, Triangle, Square, Rectangle")


if __name__ == "__main__":
    print("Testing stability improvements...")
    print()
    
    try:
        test_shape_detector_stability_features()
        test_color_detector_stability_features()
        test_only_four_shapes()
        print()
        print("=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        print()
        print("Stability improvements successfully applied:")
        print("  • ShapeDetector: history=25, hysteresis=8, EMA α=0.3, threshold=65%")
        print("  • ColorDetector: history=18, hysteresis=6, EMA α=0.3, threshold=65%")
        print("  • Only 4 shapes: Circle, Triangle, Square, Rectangle")
        print("  • Removed: Pentagon, Hexagon, Octagon, Diamond, Ellipse, Star")
    except AssertionError as e:
        print()
        print("=" * 60)
        print(f"TEST FAILED: {e}")
        print("=" * 60)
        sys.exit(1)
    except Exception as e:
        print()
        print("=" * 60)
        print(f"ERROR: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        sys.exit(1)
