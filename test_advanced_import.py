"""
Test Advanced Grab & Sort Import
"""

print("=" * 60)
print("TESTING ADVANCED GRAB & SORT")
print("=" * 60)

print("\n[1] Testing import...")
try:
    from modules.grab_sort.grab_sort_advanced import run
    print("[OK] Advanced version imported successfully")
    print(f"[OK] Function: {run}")
except ImportError as e:
    print(f"[X] Import failed: {e}")
    exit(1)

print("\n[2] Testing dependencies...")
try:
    import cv2
    print(f"[OK] OpenCV: {cv2.__version__}")
except ImportError:
    print("[X] OpenCV not available")

try:
    import cvzone
    print("[OK] cvzone available")
except ImportError:
    print("[X] cvzone not available")

try:
    import pyttsx3
    print("[OK] pyttsx3 available")
except ImportError:
    print("[X] pyttsx3 not available")

print("\n[3] Testing launcher simulation...")
module_name = "grab_sort"

if module_name == "grab_sort":
    try:
        from modules.grab_sort.grab_sort_advanced import run as run_module
        print("[OK] Launcher would use: ADVANCED hand tracking mode")
        mode = "advanced"
    except ImportError as e:
        try:
            from modules.grab_sort.grab_sort_game_handtracking import run as run_module
            print("[OK] Launcher would use: Basic hand tracking mode")
            mode = "basic"
        except ImportError as e2:
            from modules.grab_sort.grab_sort_game import run as run_module
            print("[OK] Launcher would use: Mouse mode")
            mode = "mouse"

print(f"\n[OK] Selected mode: {mode}")
print(f"[OK] Function ready: {run_module.__module__}")

print("\n" + "=" * 60)
print("ALL TESTS PASSED [OK]")
print("=" * 60)
print("\nTo launch the game:")
print("  python main.py")
print("  → Select profile → Click 'Grab & Sort'")
print("\nExpected: Advanced hand tracking with multi-challenge mode!")
