"""
Test compute_adaptive_difficulty_signal() with real session data
"""

import os
import sys
import json

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.analytics_engine import AnalyticsEngine
from core.session_logger import SessionLogger


def test_with_real_data():
    """Test compute_adaptive_difficulty_signal() with real session data."""
    
    print("=" * 60)
    print("Testing compute_adaptive_difficulty_signal() with Real Data")
    print("=" * 60)
    
    # Initialize logger and engine
    logger = SessionLogger()
    engine = AnalyticsEngine()
    
    # Get all sessions to find children with data
    all_sessions = logger.get_sessions()
    
    # Group by child_id
    children = {}
    for session in all_sessions:
        child_id = session.get("child_id")
        if child_id:
            if child_id not in children:
                children[child_id] = []
            children[child_id].append(session)
    
    print(f"\nFound {len(children)} children with session data")
    
    # Test with first few children
    for i, (child_id, sessions) in enumerate(list(children.items())[:3]):
        print(f"\n--- Child {i+1}: {child_id} ---")
        print(f"Total sessions: {len(sessions)}")
        
        # Count sessions per module
        modules = {}
        for session in sessions:
            module = session.get("module_name")
            if module:
                modules[module] = modules.get(module, 0) + 1
        
        print(f"Modules: {json.dumps(modules, indent=2)}")
        
        # Compute adaptive difficulty signals
        try:
            signals = engine.compute_adaptive_difficulty_signal(child_id, window=3)
            print(f"\nAdaptive Difficulty Signals:")
            for module, signal in signals.items():
                print(f"  {module}: {signal}")
            
            # Verify all signals are valid
            valid_signals = ["upgrade", "downgrade", "maintain"]
            for module, signal in signals.items():
                assert signal in valid_signals, f"Invalid signal '{signal}' for module '{module}'"
            
            print(f"✓ All signals are valid")
            
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print("\n" + "=" * 60)
    print("Real data test completed!")
    print("=" * 60)


if __name__ == "__main__":
    test_with_real_data()
