"""Test script to identify dashboard crash cause."""

import sys
import os
import traceback

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_dashboard_generation():
    """Test dashboard generation to identify crash cause."""
    
    print("=" * 60)
    print("DASHBOARD CRASH TEST")
    print("=" * 60)
    
    # Test 1: Check if matplotlib is available
    print("\n1. Testing matplotlib import...")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        print("   ✓ Matplotlib available")
    except ImportError as e:
        print(f"   ✗ Matplotlib not available: {e}")
        print("   Install with: pip install matplotlib")
        return
    
    # Test 2: Check if analytics modules can be imported
    print("\n2. Testing analytics module imports...")
    try:
        from analytics.velocity_dashboard import plot_velocity_dashboard
        from analytics.milestone_map import plot_milestone_map
        from analytics.difficulty_chart import plot_difficulty_history
        print("   ✓ Analytics modules imported successfully")
    except ImportError as e:
        print(f"   ✗ Analytics import failed: {e}")
        traceback.print_exc()
        return
    except Exception as e:
        print(f"   ✗ Unexpected error: {e}")
        traceback.print_exc()
        return
    
    # Test 3: Check if session data exists
    print("\n3. Checking session data...")
    sessions_dir = os.path.join("data", "sessions")
    if not os.path.exists(sessions_dir):
        print(f"   ✗ Sessions directory not found: {sessions_dir}")
        return
    
    session_files = [f for f in os.listdir(sessions_dir) if f.endswith(".json")]
    print(f"   ✓ Found {len(session_files)} session files")
    
    if len(session_files) == 0:
        print("   ⚠ No session data available - dashboard will be empty")
    
    # Test 4: Get a child ID to test with
    print("\n4. Finding child IDs...")
    child_ids = set()
    for fname in session_files[:10]:  # Check first 10 files
        try:
            import json
            with open(os.path.join(sessions_dir, fname), 'r') as f:
                data = json.load(f)
                child_id = data.get("child_id")
                if child_id:
                    child_ids.add(child_id)
        except:
            pass
    
    if not child_ids:
        print("   ✗ No child IDs found in session data")
        print("   Creating test with dummy child ID...")
        test_child_id = "test_child"
    else:
        test_child_id = list(child_ids)[0]
        print(f"   ✓ Found child IDs: {list(child_ids)[:5]}")
        print(f"   Using: {test_child_id}")
    
    # Test 5: Try to generate velocity dashboard
    print(f"\n5. Testing velocity dashboard generation for {test_child_id}...")
    try:
        reports_dir = os.path.join("data", "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        plot_velocity_dashboard(
            test_child_id,
            save_path=os.path.join(reports_dir, f"{test_child_id}_velocity_test.png")
        )
        print("   ✓ Velocity dashboard generated successfully")
    except Exception as e:
        print(f"   ✗ Velocity dashboard failed: {e}")
        traceback.print_exc()
        return
    
    # Test 6: Try to generate milestone map
    print(f"\n6. Testing milestone map generation for {test_child_id}...")
    try:
        plot_milestone_map(
            test_child_id,
            save_path=os.path.join(reports_dir, f"{test_child_id}_milestones_test.png")
        )
        print("   ✓ Milestone map generated successfully")
    except Exception as e:
        print(f"   ✗ Milestone map failed: {e}")
        traceback.print_exc()
        return
    
    # Test 7: Try to generate difficulty chart
    print(f"\n7. Testing difficulty chart generation for {test_child_id}...")
    try:
        plot_difficulty_history(
            test_child_id, "grab_sort",
            save_path=os.path.join(reports_dir, f"{test_child_id}_difficulty_test.png")
        )
        print("   ✓ Difficulty chart generated successfully")
    except Exception as e:
        print(f"   ✗ Difficulty chart failed: {e}")
        traceback.print_exc()
        return
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)
    print(f"\nDashboard images saved to: {reports_dir}")
    print("\nIf the dashboard still crashes in the main app:")
    print("  1. Check if the selected child has session data")
    print("  2. Check the console for error messages")
    print("  3. Try selecting a different child profile")

if __name__ == "__main__":
    test_dashboard_generation()
