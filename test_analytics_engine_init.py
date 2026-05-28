"""
Test script to verify Task 1.1 completion:
- AnalyticsEngine class created
- SessionAnalytics integration
- PredictiveSignals TypedDict defined
- ClassAggregates TypedDict defined
- scipy dependency added
"""

from analytics.analytics_engine import (
    AnalyticsEngine,
    PredictiveSignals,
    ClassAggregates,
    SCIPY_AVAILABLE
)

def test_analytics_engine_initialization():
    """Test that AnalyticsEngine can be initialized."""
    engine = AnalyticsEngine()
    assert engine is not None
    assert hasattr(engine, 'session_analytics')
    assert hasattr(engine, 'sessions_dir')
    print("✓ AnalyticsEngine initialized successfully")

def test_analytics_engine_with_custom_dir():
    """Test initialization with custom sessions directory."""
    engine = AnalyticsEngine(sessions_dir="custom/path")
    assert engine.sessions_dir == "custom/path"
    print("✓ AnalyticsEngine accepts custom sessions_dir")

def test_session_analytics_integration():
    """Test that SessionAnalytics is properly integrated."""
    engine = AnalyticsEngine()
    from analytics.session_analytics import SessionAnalytics
    assert isinstance(engine.session_analytics, SessionAnalytics)
    print("✓ SessionAnalytics integration verified")

def test_predictive_signals_model():
    """Test PredictiveSignals TypedDict structure."""
    expected_fields = {
        'predicted_accuracy',
        'engagement_dropoff',
        'adaptive_difficulty_signal',
        'at_risk_flag',
        'anomaly_detected'
    }
    actual_fields = set(PredictiveSignals.__annotations__.keys())
    assert expected_fields == actual_fields
    print("✓ PredictiveSignals TypedDict defined correctly")

def test_class_aggregates_model():
    """Test ClassAggregates TypedDict structure."""
    expected_fields = {
        'avg_accuracy_per_module',
        'avg_accuracy_per_week',
        'sessions_completed_count',
        'sessions_completed_trend',
        'students_at_risk',
        'avg_session_duration_vs_target'
    }
    actual_fields = set(ClassAggregates.__annotations__.keys())
    assert expected_fields == actual_fields
    print("✓ ClassAggregates TypedDict defined correctly")

def test_required_methods_exist():
    """Test that all required methods are defined."""
    engine = AnalyticsEngine()
    required_methods = [
        'compute_predictive_signals',
        'compute_rolling_accuracy_model',
        'compute_engagement_dropoff',
        'compute_adaptive_difficulty_signal',
        'compute_class_aggregates'
    ]
    for method in required_methods:
        assert hasattr(engine, method)
        assert callable(getattr(engine, method))
    print("✓ All required methods defined")

def test_scipy_dependency():
    """Test scipy availability (warning is OK if not installed)."""
    if SCIPY_AVAILABLE:
        print("✓ scipy is available")
    else:
        print("⚠ scipy not installed (will be needed for Task 2.1)")
        print("  Install with: pip install scipy>=1.7.0")

if __name__ == "__main__":
    print("=" * 60)
    print("Task 1.1 Verification: AnalyticsEngine Foundation")
    print("=" * 60)
    
    test_analytics_engine_initialization()
    test_analytics_engine_with_custom_dir()
    test_session_analytics_integration()
    test_predictive_signals_model()
    test_class_aggregates_model()
    test_required_methods_exist()
    test_scipy_dependency()
    
    print("=" * 60)
    print("✓ Task 1.1 Complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("  1. Install scipy: pip install scipy>=1.7.0")
    print("  2. Proceed to Task 1.2: Write unit tests")
    print("  3. Proceed to Task 2.1: Implement rolling accuracy prediction")
