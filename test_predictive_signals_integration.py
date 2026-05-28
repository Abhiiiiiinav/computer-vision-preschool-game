"""
Test: Predictive Signals Integration
=====================================
Tests predictive signals computation and integration with dashboards.
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from analytics.analytics_engine import AnalyticsEngine


def test_predictive_signals_integration():
    """Test predictive signals computation and validation."""
    print("\n" + "=" * 70)
    print("TEST: Predictive Signals Integration")
    print("=" * 70)
    
    # Use a child_id that has session data
    test_child_id = "e287d0ac"  # Replace with actual child_id
    
    print(f"\nTest child_id: {test_child_id}")
    
    # Create engine
    print("\n[1/6] Creating AnalyticsEngine...")
    engine = AnalyticsEngine()
    print("✓ Engine created")
    
    # Test 1: Compute predictive signals
    print("\n[2/6] Computing predictive signals...")
    signals = engine.compute_predictive_signals(test_child_id)
    print("✓ Signals computed")
    
    # Test 2: Validate predicted accuracy bounds
    print("\n[3/6] Validating predicted accuracy bounds...")
    pred_acc = signals.get("predicted_accuracy", {})
    next_session = pred_acc.get("next_session", 0)
    
    print(f"  Predicted next session accuracy: {next_session:.2%}")
    
    if not (0.0 <= next_session <= 1.0):
        print(f"  ✗ ERROR: Predicted accuracy out of bounds: {next_session}")
        return False
    
    print("✓ Predicted accuracy is within bounds [0.0, 1.0]")
    
    # Test 3: Validate risk level
    print("\n[4/6] Validating risk level...")
    risk_level = pred_acc.get("risk_level", "")
    
    print(f"  Risk level: {risk_level}")
    
    valid_risk_levels = ["low", "medium", "high", "unknown"]
    if risk_level not in valid_risk_levels:
        print(f"  ✗ ERROR: Invalid risk level: {risk_level}")
        return False
    
    print("✓ Risk level is valid")
    
    # Test 4: Validate adaptive difficulty signals
    print("\n[5/6] Validating adaptive difficulty signals...")
    difficulty_signals = signals.get("adaptive_difficulty_signal", {})
    
    print(f"  Signals for {len(difficulty_signals)} modules:")
    
    valid_signals = ["upgrade", "downgrade", "maintain"]
    for module, signal in difficulty_signals.items():
        print(f"    {module}: {signal}")
        
        if signal not in valid_signals:
            print(f"    ✗ ERROR: Invalid signal: {signal}")
            return False
    
    print("✓ All adaptive difficulty signals are valid")
    
    # Test 5: Validate flags
    print("\n[6/6] Validating flags...")
    at_risk = signals.get("at_risk_flag", False)
    anomaly = signals.get("anomaly_detected", False)
    
    print(f"  At-risk flag: {at_risk}")
    print(f"  Anomaly detected: {anomaly}")
    
    if not isinstance(at_risk, bool):
        print(f"  ✗ ERROR: at_risk_flag is not boolean: {type(at_risk)}")
        return False
    
    if not isinstance(anomaly, bool):
        print(f"  ✗ ERROR: anomaly_detected is not boolean: {type(anomaly)}")
        return False
    
    print("✓ Flags are valid booleans")
    
    # Summary
    print("\n" + "=" * 70)
    print("✓ ALL PREDICTIVE SIGNAL TESTS PASSED")
    print("=" * 70)
    
    # Display full signals for review
    print("\nComplete Predictive Signals:")
    print("-" * 70)
    print(f"Predicted Accuracy: {pred_acc}")
    print(f"Engagement Dropoff: {signals.get('engagement_dropoff', {})}")
    print(f"Adaptive Difficulty: {difficulty_signals}")
    print(f"At-Risk: {at_risk}")
    print(f"Anomaly: {anomaly}")
    print("=" * 70)
    
    return True


if __name__ == "__main__":
    try:
        success = test_predictive_signals_integration()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED WITH EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
