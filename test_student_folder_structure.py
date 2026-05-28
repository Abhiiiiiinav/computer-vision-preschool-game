"""
Test script to verify dashboard reports are organized in student-specific folders.
Expected structure:
    data/reports/{child_id}/velocity.png
    data/reports/{child_id}/milestones.png
    data/reports/{child_id}/difficulty.png
"""

import os
import sys

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from analytics.velocity_dashboard import plot_velocity_dashboard
from analytics.milestone_map import plot_milestone_map
from analytics.difficulty_chart import plot_difficulty_history

def test_student_folder_structure():
    """Test that dashboard reports are saved in student-specific folders."""
    
    # Use a test child ID
    test_child_id = "e287d0ac"
    
    # Get student name
    from core.child_profile import ChildProfileManager
    manager = ChildProfileManager()
    profile = manager.get_child(test_child_id)
    student_name = profile.name if profile else test_child_id
    student_name_safe = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in student_name)
    student_name_safe = student_name_safe.replace(' ', '_')
    
    print(f"\n{'='*60}")
    print(f"Testing Student Folder Structure for: {student_name} ({test_child_id})")
    print(f"{'='*60}\n")
    
    # Expected folder structure (folder name = student name)
    expected_folder = os.path.join(PROJECT_ROOT, "data", "reports", student_name_safe)
    expected_files = {
        "Progress Report": os.path.join(expected_folder, f"{student_name_safe}_Progress.png"),
        "Achievements": os.path.join(expected_folder, f"{student_name_safe}_Achievements.png"),
        "Challenge Levels": os.path.join(expected_folder, f"{student_name_safe}_Challenge_Levels.png")
    }
    
    print(f"Expected folder: {expected_folder}")
    print(f"Student name: {student_name}\n")
    
    # Generate dashboards
    print("1. Generating velocity dashboard...")
    try:
        plot_velocity_dashboard(test_child_id)
        print("   ✓ Velocity dashboard generated")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n2. Generating milestone map...")
    try:
        plot_milestone_map(test_child_id)
        print("   ✓ Milestone map generated")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n3. Generating difficulty chart...")
    try:
        plot_difficulty_history(test_child_id, "grab_sort")
        print("   ✓ Difficulty chart generated")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Verify folder structure
    print(f"\n{'='*60}")
    print("Verification Results:")
    print(f"{'='*60}\n")
    
    if os.path.exists(expected_folder):
        print(f"✓ Student folder exists: {expected_folder}")
    else:
        print(f"✗ Student folder NOT found: {expected_folder}")
        return False
    
    all_files_exist = True
    for file_name, file_path in expected_files.items():
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"✓ {file_name} exists ({file_size:,} bytes)")
        else:
            print(f"✗ {file_name} NOT found")
            all_files_exist = False
    
    # List all files in the student folder
    print(f"\nFiles in {expected_folder}:")
    if os.path.exists(expected_folder):
        files = os.listdir(expected_folder)
        for f in files:
            print(f"  - {f}")
    
    # Check for old flat structure files (should not exist for new reports)
    print(f"\n{'='*60}")
    print("Checking for old flat structure (these are old files):")
    print(f"{'='*60}\n")
    
    reports_root = os.path.join(PROJECT_ROOT, "data", "reports")
    old_files = [
        f"{test_child_id}_velocity.png",
        f"{test_child_id}_milestones.png",
        f"{test_child_id}_difficulty.png"
    ]
    
    for old_file in old_files:
        old_path = os.path.join(reports_root, old_file)
        if os.path.exists(old_path):
            print(f"⚠ Old file exists (can be deleted): {old_file}")
        else:
            print(f"✓ No old file: {old_file}")
    
    print(f"\n{'='*60}")
    if all_files_exist:
        print("✓ SUCCESS: All reports are in student-specific folder!")
    else:
        print("✗ FAILURE: Some reports are missing")
    print(f"{'='*60}\n")
    
    return all_files_exist


if __name__ == "__main__":
    success = test_student_folder_structure()
    sys.exit(0 if success else 1)
