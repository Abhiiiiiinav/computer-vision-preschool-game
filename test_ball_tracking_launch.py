"""
Test script to verify ball tracking game launches correctly from main launcher.
"""
import subprocess
import sys
import os

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
src_main = os.path.join(PROJECT_ROOT, "src", "main.py")

print(f"Testing ball tracking launch...")
print(f"Python: {sys.executable}")
print(f"Game path: {src_main}")
print(f"Working dir: {os.path.join(PROJECT_ROOT, 'src')}")
print("\nLaunching game with --pygame flag...")
print("=" * 60)

try:
    result = subprocess.run(
        [sys.executable, src_main, "--pygame"],
        cwd=os.path.join(PROJECT_ROOT, "src"),
        capture_output=False,
        timeout=5
    )
    print(f"\nGame exited with code: {result.returncode}")
except subprocess.TimeoutExpired:
    print("\nGame is running (timeout after 5s - this is expected)")
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
