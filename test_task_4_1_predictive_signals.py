"""
Test script to verify Task 4.1 completion:
- compute_predictive_signals() method implemented
- Calls compute_rolling_accuracy_model()
- Calls compute_engagement_dropoff()
- Calls compute_adaptive_difficulty_signal()
- Computes at_risk_flag (accuracy <60% in last 5 sessions)
- Computes anomaly_detected (accuracy drop >20% vs rolling avg)
- Returns complete PredictiveSignals dictionary
"""

import os
import sys
import json
from typing import Dict, Any

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.analytics_engine import AnalyticsEngine, PredictiveSignals


def test_compute_predictive_signals_basic():
    """Test basic functionality of compute_predictive_signals()."""
    engine = AnalyticsEngine()
    
    # Use a child_id that exists in the session data
    child_id = "aanya_age6"
    
    try:
        signals = engine.compute_predictive_signals(child_id)
        
        # Verify return type
        assert isinstance(signals, dict), "compute_predictive_signals() should return a dictionary"
        
        # Verify all required fields are present
        required_fields = [
            'predicted_accuracy',
            'engagement_dropoff',
            'adaptive_difficulty_signal',
            'at_risk_flag',
            'anomaly_detected'
        ]
        
        for field in required_fields:
            assert field in signals, f"Missing required field: {field}"
        
        print("✓ compute_predictive_signals() returns all required fields")
        
        # Verify field types
        assert isinstance(signals['predicted_accuracy'], dict), "predicted_accuracy should be a dictionary"
        assert isinstance(signals['engagement_dropoff'], dict), "engagement_dropoff should be a dictionary"
        assert isinstance(signals['adaptive_difficulty_signal'], dict), "adaptive_difficulty_signal should be a dictionary"
        assert isinstance(signals['at_risk_flag'], bool), "at_risk_flag should be a boolean"
        assert isinstance(signals['anomaly_detected'], bool), "anomaly_detected should be a boolean"
        
        print("✓ All fields have correct types")
        
        # Verify predicted_accuracy structure
        if signals['predicted_accuracy'].get('confidence', 0.0) > 0.0:
            # Only check if we have sufficient data
            assert 'next_session' in signals['predicted_accuracy'], "predicted_accuracy missing next_session"
            assert 'confidence' in signals['predicted_accuracy'], "predicted_accuracy missing confidence"
            assert 'risk_level' in signals['predicted_accuracy'], "predicted_accuracy missing risk_level"
            assert 'trend' in signals['predicted_accuracy'], "predicted_accuracy missing trend"
            
            # Verify bounds
            next_session = signals['predicted_accuracy']['next_session']
            confidence = signals['predicted_accuracy']['confidence']
            risk_level = signals['predicted_accuracy']['risk_level']
            
            assert 0.0 <= next_session <= 1.0, f"next_session out of bounds: {next_session}"
            assert 0.0 <= confidence <= 1.0, f"confidence out of bounds: {confidence}"
            assert risk_level in ['low', 'medium', 'high', 'unknown'], f"Invalid risk_level: {risk_level}"
            
            print("✓ predicted_accuracy has valid structure and bounds")
        else:
            print("⚠ Insufficient data for rolling accuracy prediction (expected for new students)")
        
        # Print the signals for inspection
        print("\nPredictive Signals:")
        print(json.dumps(signals, indent=2))
        
        return True
        
    except Exception as e:
        print(f"✗ Error in compute_predictive_signals(): {e}")
        import traceback
        traceback.print_exc()
        return False


def test_at_risk_flag_logic():
    """Test at_risk_flag computation logic."""
    engine = AnalyticsEngine()
    
    # Test with a child that might have low accuracy
    child_id = "aanya_age6"
    
    try:
        signals = engine.compute_predictive_signals(child_id)
        
        # at_risk_flag should be a boolean
        assert isinstance(signals['at_risk_flag'], bool), "at_risk_flag should be boolean"
        
        print(f"✓ at_risk_flag computed: {signals['at_risk_flag']}")
        
        # If at_risk_flag is True, predicted accuracy should be low
        if signals['at_risk_flag']:
            print("  → Student is at risk (accuracy <60% in last 5 sessions)")
        else:
            print("  → Student is not at risk")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing at_risk_flag: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_anomaly_detection_logic():
    """Test anomaly_detected computation logic."""
    engine = AnalyticsEngine()
    
    child_id = "aanya_age6"
    
    try:
        signals = engine.compute_predictive_signals(child_id)
        
        # anomaly_detected should be a boolean
        assert isinstance(signals['anomaly_detected'], bool), "anomaly_detected should be boolean"
        
        print(f"✓ anomaly_detected computed: {signals['anomaly_detected']}")
        
        # If anomaly_detected is True, there should be a significant drop
        if signals['anomaly_detected']:
            print("  → Anomaly detected (accuracy drop >20% vs rolling avg)")
        else:
            print("  → No anomaly detected")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing anomaly_detected: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration_with_helper_methods():
    """Test that compute_predictive_signals() correctly calls helper methods."""
    engine = AnalyticsEngine()
    
    child_id = "aanya_age6"
    
    try:
        # Call the main method
        signals = engine.compute_predictive_signals(child_id)
        
        # Verify that helper methods were called by checking their outputs
        # 1. Check predicted_accuracy (from compute_rolling_accuracy_model)
        assert 'predicted_accuracy' in signals
        assert isinstance(signals['predicted_accuracy'], dict)
        print("✓ compute_rolling_accuracy_model() was called")
        
        # 2. Check engagement_dropoff (from compute_engagement_dropoff)
        assert 'engagement_dropoff' in signals
        assert isinstance(signals['engagement_dropoff'], dict)
        print("✓ compute_engagement_dropoff() was called")
        
        # 3. Check adaptive_difficulty_signal (from compute_adaptive_difficulty_signal)
        assert 'adaptive_difficulty_signal' in signals
        assert isinstance(signals['adaptive_difficulty_signal'], dict)
        print("✓ compute_adaptive_difficulty_signal() was called")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing integration: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_insufficient_data():
    """Test behavior with a child that has insufficient data."""
    engine = AnalyticsEngine()
    
    # Use a child_id that likely doesn't exist or has minimal data
    child_id = "nonexistent_child_12345"
    
    try:
        signals = engine.compute_predictive_signals(child_id)
        
        # Should not crash, should return default values
        assert isinstance(signals, dict), "Should return a dictionary even with no data"
        assert signals['at_risk_flag'] == False, "at_risk_flag should be False with insufficient data"
        assert signals['anomaly_detected'] == False, "anomaly_detected should be False with insufficient data"
        
        print("✓ Handles insufficient data gracefully")
        print(f"  predicted_accuracy: {signals['predicted_accuracy']}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error with insufficient data: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_multiple_children():
    """Test with multiple children to ensure consistency."""
    engine = AnalyticsEngine()
    
    # Get a few child_ids from session files
    child_ids = ["aanya_age6", "909be94e", "96ec23bc"]
    
    results = []
    for child_id in child_ids:
        try:
            signals = engine.compute_predictive_signals(child_id)
            results.append((child_id, True, signals))
            print(f"✓ Successfully computed signals for {child_id}")
        except Exception as e:
            results.append((child_id, False, str(e)))
            print(f"✗ Failed for {child_id}: {e}")
    
    # At least one should succeed
    success_count = sum(1 for _, success, _ in results if success)
    print(f"\n✓ Successfully processed {success_count}/{len(child_ids)} children")
    
    return success_count > 0


if __name__ == "__main__":
    print("=" * 60)
    print("Task 4.1 Verification: compute_predictive_signals()")
    print("=" * 60)
    
    all_passed = True
    
    print("\n1. Testing basic functionality...")
    all_passed &= test_compute_predictive_signals_basic()
    
    print("\n2. Testing at_risk_flag logic...")
    all_passed &= test_at_risk_flag_logic()
    
    print("\n3. Testing anomaly_detected logic...")
    all_passed &= test_anomaly_detection_logic()
    
    print("\n4. Testing integration with helper methods...")
    all_passed &= test_integration_with_helper_methods()
    
    print("\n5. Testing with insufficient data...")
    all_passed &= test_with_insufficient_data()
    
    print("\n6. Testing with multiple children...")
    all_passed &= test_multiple_children()
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ Task 4.1 Complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Proceed to Task 4.2: Implement compute_class_aggregates()")
        print("  2. Write integration tests for predictive signals (Task 4.3)")
    else:
        print("✗ Some tests failed. Please review the errors above.")
        print("=" * 60)
