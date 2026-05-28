"""
Test Grab & Sort fallback logic
"""

print("=" * 60)
print("TESTING GRAB & SORT FALLBACK LOGIC")
print("=" * 60)

# Test 1: Try importing hand tracking version
print("\n[1] Testing hand tracking version import...")
try:
    from modules.grab_sort.grab_sort_game_handtracking import run as run_handtracking
    from modules.grab_sort.grab_sort_game_handtracking import CV2_AVAILABLE
    print(f"[OK] Hand tracking module imported")
    print(f"   CV2_AVAILABLE = {CV2_AVAILABLE}")
    
    if not CV2_AVAILABLE:
        print("   [!] cvzone not available - should use mouse version instead")
except ImportError as e:
    print(f"[X] Failed to import hand tracking version: {e}")
    run_handtracking = None

# Test 2: Try importing mouse version
print("\n[2] Testing mouse version import...")
try:
    from modules.grab_sort.grab_sort_game import run as run_mouse
    print("[OK] Mouse version imported")
except ImportError as e:
    print(f"[X] Failed to import mouse version: {e}")
    run_mouse = None

# Test 3: Simulate launcher logic
print("\n[3] Simulating launcher fallback logic...")
try:
    from modules.grab_sort.grab_sort_game_handtracking import run as run_module
    print("   -> Trying hand tracking first...")
    print("   [OK] Would use hand tracking")
except ImportError as e:
    from modules.grab_sort.grab_sort_game import run as run_module
    print(f"   -> Hand tracking failed ({e})")
    print("   [OK] Falling back to mouse version")

print("\n" + "=" * 60)
print("FALLBACK TEST COMPLETE")
print("=" * 60)
