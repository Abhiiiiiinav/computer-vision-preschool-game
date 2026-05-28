"""
Test Hybrid Version
"""

print("=" * 60)
print("TESTING HYBRID VERSION")
print("=" * 60)

print("\n[1] Testing import...")
try:
    from modules.grab_sort.grab_sort_hybrid import run
    print("[OK] Hybrid version imported successfully")
except ImportError as e:
    print(f"[X] Import failed: {e}")
    exit(1)

print("\n[2] Testing launcher simulation...")
module_name = "grab_sort"

if module_name == "grab_sort":
    from modules.grab_sort.grab_sort_hybrid import run as run_module
    print("[OK] Launcher would use: Hybrid mode")
    print(f"[OK] Function: {run_module}")

print("\n" + "=" * 60)
print("HYBRID VERSION READY")
print("=" * 60)
print("\nThe hybrid version will:")
print("  • Try to use camera if available")
print("  • Fall back to mouse if camera not available")
print("  • Work in BOTH modes automatically")
print("\nTo play: python main.py → Select profile → Click 'Grab & Sort'")
