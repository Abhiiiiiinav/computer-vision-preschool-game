"""
Example: Compute Predictive Signals
====================================
This script demonstrates how to compute predictive signals for a student
using the AnalyticsEngine.
"""

from analytics.analytics_engine import AnalyticsEngine

# Example 1: Compute all predictive signals
print("Example 1: Compute all predictive signals")
print("=" * 60)

# Replace with actual child_id from your system
child_id = "e287d0ac"  # Example child_id

# Create engine instance
engine = AnalyticsEngine()

# Compute predictive signals
signals = engine.compute_predictive_signals(child_id)

# Display results
print(f"\nPredictive Signals for child_id: {child_id}")
print("-" * 60)

print("\n1. Rolling Accuracy Prediction:")
pred_acc = signals.get("predicted_accuracy", {})
print(f"   Next session accuracy: {pred_acc.get('next_session', 0):.2%}")
print(f"   Confidence: {pred_acc.get('confidence', 0):.2%}")
print(f"   Risk level: {pred_acc.get('risk_level', 'unknown')}")
print(f"   Trend: {pred_acc.get('trend', 'unknown')}")

print("\n2. Engagement Dropoff:")
dropoff = signals.get("engagement_dropoff", {})
for module, rate in dropoff.items():
    print(f"   {module}: {rate:.1%} dropout rate")

print("\n3. Adaptive Difficulty Signals:")
difficulty = signals.get("adaptive_difficulty_signal", {})
for module, signal in difficulty.items():
    print(f"   {module}: {signal}")

print("\n4. Flags:")
print(f"   At-risk: {signals.get('at_risk_flag', False)}")
print(f"   Anomaly detected: {signals.get('anomaly_detected', False)}")

print("\n" + "=" * 60)

# Example 2: Compute rolling accuracy model only
print("\nExample 2: Compute rolling accuracy model")
print("=" * 60)

prediction = engine.compute_rolling_accuracy_model(child_id, window=5)

print(f"\nRolling Accuracy Model (5-session window):")
print(f"  Predicted next session: {prediction.get('next_session', 0):.2%}")
print(f"  Confidence (R²): {prediction.get('confidence', 0):.2%}")
print(f"  Risk level: {prediction.get('risk_level', 'unknown')}")
print(f"  Trend: {prediction.get('trend', 'unknown')}")

print("\n" + "=" * 60)

# Example 3: Compute adaptive difficulty signals
print("\nExample 3: Compute adaptive difficulty signals")
print("=" * 60)

signals = engine.compute_adaptive_difficulty_signal(child_id, window=3)

print(f"\nAdaptive Difficulty Signals (3-session window):")
for module, signal in signals.items():
    emoji = "⬆️" if signal == "upgrade" else "⬇️" if signal == "downgrade" else "➡️"
    print(f"  {module}: {signal} {emoji}")

print("\n" + "=" * 60)
