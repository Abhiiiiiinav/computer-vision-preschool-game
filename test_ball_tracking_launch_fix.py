"""Test script to verify Ball Tracking game launches correctly."""

import sys
import os
import subprocess
import time

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

def test_ball_tracking_launch():
    """Test that Ball Tracking game can be launched via subprocess."""
    
    print("=" * 60)
    print("BALL TRACKING LAUNCH TEST")
    print("=" * 60)
    
    # Test 1: Check if src/main.py exists
    print("\n1. Checking if src/main.py exists...")
    src_main = os.path.join(PROJECT_ROOT, "src", "main.py")
    
    if not os.path.exists(src_main):
        print(f"   ✗ File not found: {src_main}")
        return False
    
    print(f"   ✓ Found: {src_main}")
    
    # Test 2: Try to launch the game using Popen (non-blocking)
    print("\n2. Testing subprocess launch (Popen - non-blocking)...")
    try:
        process = subprocess.Popen(
            [sys.executable, src_main, "--pygame"],
            cwd=os.path.join(PROJECT_ROOT, "src"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"   ✓ Process started with PID: {process.pid}")
        
        # Wait a moment to see if it crashes immediately
        time.sleep(2)
        
        # Check if process is still running
        poll_result = process.poll()
        if poll_result is None:
            print("   ✓ Process is running (game window should be visible)")
            print("\n   NOTE: The game window should now be open.")
            print("   Close the game window to continue this test.")
            
            # Wait for user to close the game
            process.wait()
            print("\n   ✓ Game closed successfully")
            return True
        else:
            print(f"   ✗ Process exited immediately with code: {poll_result}")
            stdout, stderr = process.communicate()
            if stderr:
                print(f"   Error output: {stderr.decode()}")
            return False
            
    except Exception as e:
        print(f"   ✗ Launch failed: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    success = test_ball_tracking_launch()
    
    if success:
        print("\n✅ Ball Tracking launch is working correctly!")
        print("\nThe game should now launch when you:")
        print("  1. Run: python main.py")
        print("  2. Select a child profile")
        print("  3. Click on 'Ball Tracking' module")
    else:
        print("\n❌ Ball Tracking launch test failed")
        print("\nTroubleshooting:")
        print("  1. Check if src/main.py exists")
        print("  2. Try running directly: python src/main.py --pygame")
        print("  3. Check for error messages above")
