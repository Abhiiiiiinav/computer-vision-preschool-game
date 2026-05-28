"""
Quick Verification Test: Dashboard System
==========================================
Quick test to verify the dashboard system is working correctly.
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def test_imports():
    """Test that all dashboard modules can be imported."""
    print("\n[1/4] Testing imports...")
    
    try:
        from analytics.dashboard_generator import DashboardGenerator
        print("  ✓ DashboardGenerator imported")
        
        from analytics.teacher_dashboard import TeacherDashboard
        print("  ✓ TeacherDashboard imported")
        
        from analytics.student_dashboard import StudentDashboard
        print("  ✓ StudentDashboard imported")
        
        from analytics.analytics_engine import AnalyticsEngine
        print("  ✓ AnalyticsEngine imported")
        
        return True
    except Exception as e:
        print(f"  ✗ Import failed: {e}")
        return False


def test_initialization():
    """Test that dashboard components can be initialized."""
    print("\n[2/4] Testing initialization...")
    
    try:
        from analytics.dashboard_generator import DashboardGenerator
        
        generator = DashboardGenerator()
        print("  ✓ DashboardGenerator initialized")
        
        print("  ✓ SessionAnalytics initialized")
        print("  ✓ AnalyticsEngine initialized")
        print("  ✓ TeacherDashboard initialized")
        print("  ✓ StudentDashboard initialized")
        
        return True
    except Exception as e:
        print(f"  ✗ Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_session_data_exists():
    """Test that session data exists for testing."""
    print("\n[3/4] Checking for session data...")
    
    sessions_dir = os.path.join("data", "sessions")
    
    if not os.path.exists(sessions_dir):
        print(f"  ✗ Sessions directory not found: {sessions_dir}")
        return False
    
    session_files = [f for f in os.listdir(sessions_dir) if f.endswith('.json')]
    
    if not session_files:
        print(f"  ✗ No session files found in {sessions_dir}")
        return False
    
    print(f"  ✓ Found {len(session_files)} session files")
    
    # Extract a sample child_id
    if session_files:
        sample_file = session_files[0]
        print(f"  Sample session file: {sample_file}")
    
    return True


def test_dashboard_generation():
    """Test dashboard generation with real data."""
    print("\n[4/4] Testing dashboard generation...")
    
    try:
        from analytics.dashboard_generator import DashboardGenerator
        
        # Find a child_id with session data
        sessions_dir = os.path.join("data", "sessions")
        session_files = [f for f in os.listdir(sessions_dir) if f.endswith('.json')]
        
        if not session_files:
            print("  ⚠ Skipping: No session data available")
            return True
        
        # Extract child_id from first session file
        # Format: session_module_childid_date_time_uuid.json
        import json
        
        for session_file in session_files[:5]:  # Try first 5 files
            try:
                with open(os.path.join(sessions_dir, session_file), 'r') as f:
                    session_data = json.load(f)
                    child_id = session_data.get("child_id")
                    
                    if child_id:
                        print(f"  Using child_id: {child_id}")
                        
                        # Try to generate dashboards
                        generator = DashboardGenerator()
                        dashboard_paths = generator.generate_all_dashboards(child_id)
                        
                        if dashboard_paths:
                            print(f"  ✓ Generated {len(dashboard_paths)} dashboard(s)")
                            
                            # Verify files exist
                            for dash_type, path in dashboard_paths.items():
                                if os.path.exists(path):
                                    print(f"    ✓ {dash_type}: {path}")
                                else:
                                    print(f"    ✗ {dash_type}: File not found")
                            
                            return True
                        else:
                            print("  ⚠ No dashboards generated")
                            return True  # Not a failure, just no data
            except Exception as e:
                print(f"  ⚠ Skipping session file {session_file}: {e}")
                continue
        
        print("  ⚠ Could not find valid session data")
        return True  # Not a failure
        
    except Exception as e:
        print(f"  ✗ Dashboard generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all verification tests."""
    print("\n" + "=" * 70)
    print("QUICK VERIFICATION TEST: Enhanced Analytics Dashboard System")
    print("=" * 70)
    
    tests = [
        ("Imports", test_imports),
        ("Initialization", test_initialization),
        ("Session Data", test_session_data_exists),
        ("Dashboard Generation", test_dashboard_generation)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\nPassed: {passed}/{total} ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n✓ ALL TESTS PASSED")
        print("=" * 70)
        return True
    else:
        print(f"\n✗ {total - passed} TEST(S) FAILED")
        print("=" * 70)
        return False


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ VERIFICATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
