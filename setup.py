"""
Setup Script — Run ONCE before first use
==========================================
Creates demo teachers, classes, and placeholder students.

Usage:
    python setup.py
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.profile_manager import ProfileManager


def main():
    print("=" * 60)
    print("  Smart Learning System — First-Time Setup")
    print("=" * 60)

    pm = ProfileManager()

    # Check if already set up
    if pm.db["teachers"]:
        print("\n[Setup] Database already has teachers:")
        for t in pm.get_all_teachers():
            print(f"  - {t['name']} (PIN: {t['pin']})")
        print("\nTo reset, delete data/school_data.json and re-run.")
        return

    # Create teachers
    print("\n[1/3] Creating teachers...")
    t1 = pm.create_teacher("Ms. Sharma", pin="1234")
    t2 = pm.create_teacher("Mr. Patel", pin="5678")

    # Create classes
    print("\n[2/3] Creating classes...")
    c1 = pm.create_class(t1, "Kindergarten A", age_range="5-6")
    c2 = pm.create_class(t1, "Kindergarten B", age_range="4-5")
    c3 = pm.create_class(t2, "Nursery", age_range="3-4")

    # Create placeholder students
    print("\n[3/3] Creating placeholder students...")
    pm.bulk_create_numbered(c1, count=28, age=5)
    pm.bulk_create_numbered(c2, count=25, age=4)
    pm.bulk_create_numbered(c3, count=20, age=3)

    print("\n" + "=" * 60)
    print("  Setup complete!")
    print("=" * 60)
    print(f"\n  Teachers:")
    print(f"    Ms. Sharma  — PIN: 1234  (Kindergarten A & B)")
    print(f"    Mr. Patel   — PIN: 5678  (Nursery)")
    print(f"\n  Students: 73 placeholder profiles created")
    print(f"  Rename them via the Teacher Panel.")
    print(f"\n  Run: python main.py")


if __name__ == "__main__":
    main()
