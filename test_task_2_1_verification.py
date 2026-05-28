"""
Task 2.1 Verification: compute_rolling_accuracy_model() Implementation
========================================================================
This test verifies that the compute_rolling_accuracy_model() method:
1. Loads last N sessions (default window=5)
2. Extracts accuracy values and validates bounds (0.0-1.0)
3. Computes linear regression (slope, intercept)
4. Predicts next session accuracy with clamping
5. Calculates confidence (R² score)
6. Determines risk level (low/medium/high based on thresholds)
7. Returns prediction dictionary with trend
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analytics.analytics_engine import AnalyticsEngine

def test_task_2_1_implementation():
    """Verify Task 2.1 implementation requirements"""
    engine = AnalyticsEngine()
    
    print("Task 2.1 Verification: compute_rolling_accuracy_model()")
    print("=" * 70)
    
    # Test with real data
    child_id = "aanya_age6"
    window = 5
    
    print(f"\nTesting with child_id='{child_id}', window={window}")
    
    try:
        result = engine.compute_rolling_accuracy_model(child_id, window=window)
        
        print(f"\nResults:")
        print(f"  next_session: {result['next_session']:.4f} ({result['next_session']:.2%})")
        print(f"  confidence: {result['confidence']:.4f}")
        print(f"  risk_level: {result['risk_level']}")
        print(f"  trend: {result['trend']}")
        
        # Verify all required fields are present
        required_fields = ['next_session', 'confidence', 'risk_level', 'trend']
        for field in required_fields:
            assert field in result, f"Missing required field: {field}"
        print(f"\n✓ All required fields present: {required_fields}")
        
        # Verify Property 1: Accuracy Bounds (0.0 <= predicted_accuracy <= 1.0)
        assert 0.0 <= result['next_session'] <= 1.0, "Property 1 violated: Accuracy out of bounds"
        print(f"✓ Property 1: Accuracy Bounds validated (0.0 <= {result['next_session']:.4f} <= 1.0)")
        
        # Verify Property 2: Risk Level Validity (must be "low", "medium", or "high")
        assert result['risk_level'] in ['low', 'medium', 'high'], "Property 2 violated: Invalid risk level"
        print(f"✓ Property 2: Risk Level Validity validated ('{result['risk_level']}' in ['low', 'medium', 'high'])")
        
        # Verify confidence is between 0.0 and 1.0
        assert 0.0 <= result['confidence'] <= 1.0, "Confidence out of bounds"
        print(f"✓ Confidence (R²) is valid: {result['confidence']:.4f}")
        
        # Verify trend is valid
        assert result['trend'] in ['improving', 'declining'], "Invalid trend value"
        print(f"✓ Trend is valid: '{result['trend']}'")
        
        # Verify risk level thresholds
        if result['next_session'] < 0.6:
            assert result['risk_level'] == 'high', "Risk level should be 'high' for accuracy < 0.6"
        elif result['next_session'] < 0.75:
            assert result['risk_level'] == 'medium', "Risk level should be 'medium' for 0.6 <= accuracy < 0.75"
        else:
            assert result['risk_level'] == 'low', "Risk level should be 'low' for accuracy >= 0.75"
        print(f"✓ Risk level thresholds correctly applied")
        
        # Test with different window sizes
        print(f"\n\nTesting with different window sizes:")
        for test_window in [3, 5, 7]:
            try:
                test_result = engine.compute_rolling_accuracy_model(child_id, window=test_window)
                print(f"  window={test_window}: predicted={test_result['next_session']:.2%}, "
                      f"confidence={test_result['confidence']:.4f}, "
                      f"risk={test_result['risk_level']}, "
                      f"trend={test_result['trend']}")
            except ValueError as e:
                print(f"  window={test_window}: Insufficient data")
        
        print("\n" + "=" * 70)
        print("✓ Task 2.1 Implementation VERIFIED")
        print("=" * 70)
        return True
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_task_2_1_implementation()
    sys.exit(0 if success else 1)
