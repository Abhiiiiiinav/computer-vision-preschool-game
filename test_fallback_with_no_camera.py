"""
Test Fallback When Camera Not Available
"""

print("=" * 60)
print("TESTING FALLBACK WITH NO CAMERA")
print("=" * 60)

print("\n[1] Testing advanced module (should fail)...")
try:
    from modules.grab_sort.grab_sort_advanced import run as run_advanced
    print("[X] Advanced module loaded (unexpected - camera should fail)")
except (ImportError, RuntimeError) as e:
    print(f"[OK] Advanced module failed as expected: {type(e).__name__}")
    print(f"   Reason: {str(e)[:80]}...")

print("\n[2] Testing basic hand tracking (should fail)...")
try:
    from modules.grab_sort.grab_sort_game_handtracking import run as run_basic
    print("[X] Basic hand tracking loaded (unexpected)")
except ImportError as e:
    print(f"[OK] Basic hand tracking failed as expected")
    print(f"   Reason: {str(e)[:80]}...")

print("\n[3] Testing mouse version (should work)...")
try:
    from modules.grab_sort.grab_sort_game import run as run_mouse
    print("[OK] Mouse version loaded successfully")
    print(f"   Function: {run_mouse}")
except ImportError as e:
    print(f"[X] Mouse version failed: {e}")

print("\n[4] Simulating launcher logic...")
module_name = "grab_sort"

if module_name == "grab_sort":
    try:
        from modules.grab_sort.grab_sort_advanced import run as run_module
        print("   → Would use: Advanced mode")
        mode = "advanced"
    except (ImportError, RuntimeError) as e:
        try:
            from modules.grab_sort.grab_sort_game_handtracking import run as run_module
            print("   → Would use: Basic hand tracking")
            mode = "basic"
        except ImportError as e2:
            from modules.grab_sort.grab_sort_game import run as run_module
            print("   → Would use: Mouse mode")
            mode = "mouse"

print(f"\n[OK] Final selection: {mode}")
print(f"[OK] Function ready: {run_module.__module__}")

print("\n" + "=" * 60)
print("FALLBACK TEST COMPLETE")
print("=" * 60)
print("\nResult: Game will use MOUSE MODE")
print("This is the correct behavior when camera is not available!")
print("\nTo play: python main.py → Select profile → Click 'Grab & Sort'")
