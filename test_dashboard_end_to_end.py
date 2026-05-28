"""
End-to-End Test: Enhanced Analytics Dashboard System
=====================================================
Tests complete dashboard generation workflow with real session data.
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from analytics.dashboard_generator import DashboardGenerator


def test_end_to_end_dashboard_generation():
    """Test complete end-to-end dashboard generation."""
    print("\n" + "=" * 70)
    print("END-TO-END TEST: Dashboard Generation")
    print("=" * 70)
    
    # Use a child_id that has session data
    # You can find child_ids by looking at session files in data/sessions/
    test_child_id = "e287d0ac"  # Replace with actual child_id from your system
    
    print(f"\nTest child_id: {test_child_id}")
    
    # Step 1: Create generator
    print("\n[1/5] Creating DashboardGenerator...")
    generator = DashboardGenerator()
    print("✓ Generator created")
    
    # Step 2: Generate all dashboards
    print("\n[2/5] Generating all dashboards...")
    dashboard_paths = generator.generate_all_dashboards(test_child_id)
    
    # Step 3: Verify all dashboards were generated
    print("\n[3/5] Verifying dashboard files...")
    
    expected_dashboards = ["teacher", "student", "velocity", "milestone", "difficulty"]
    generated_count = 0
    
    for dash_type in expected_dashboards:
        if dash_type in dashboard_paths:
            path = dashboard_paths[dash_type]
            
            # Check if file exists
            if os.path.exists(path):
                file_size = os.path.getsize(path)
                print(f"✓ {dash_type}: {path} ({file_size:,} bytes)")
                generated_count += 1
                
                # Verify file size is reasonable
                if file_size < 10 * 1024:
                    print(f"  ⚠ Warning: File size is very small ({file_size} bytes)")
                elif file_size > 5 * 1024 * 1024:
                    print(f"  ⚠ Warning: File size is very large ({file_size} bytes)")
            else:
                print(f"✗ {dash_type}: File not found at {path}")
        else:
            print(f"✗ {dash_type}: Not generated")
    
    # Step 4: Verify folder structure
    print("\n[4/5] Verifying folder structure...")
    
    # Extract student name from first dashboard path
    if dashboard_paths:
        first_path = list(dashboard_paths.values())[0]
        reports_dir = os.path.dirname(first_path)
        
        if os.path.exists(reports_dir):
            print(f"✓ Reports folder exists: {reports_dir}")
            
            # List all files in folder
            files = os.listdir(reports_dir)
            print(f"  Files in folder: {len(files)}")
            for file in files:
                print(f"    - {file}")
        else:
            print(f"✗ Reports folder not found: {reports_dir}")
    
    # Step 5: Summary
    print("\n[5/5] Test Summary")
    print("-" * 70)
    print(f"Expected dashboards: {len(expected_dashboards)}")
    print(f"Generated dashboards: {generated_count}")
    print(f"Success rate: {generated_count / len(expected_dashboards) * 100:.0f}%")
    
    if generated_count == len(expected_dashboards):
        print("\n✓ ALL TESTS PASSED")
        print("=" * 70)
        return True
    else:
        print(f"\n✗ SOME TESTS FAILED ({len(expected_dashboards) - generated_count} missing)")
        print("=" * 70)
        return False


if __name__ == "__main__":
    try:
        success = test_end_to_end_dashboard_generation()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ TEST FAILED WITH EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
