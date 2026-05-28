"""Test if Grab & Sort can be launched from the launcher"""
import sys

# Mock pygame to prevent window from hanging
import pygame

# Patch event.get to return QUIT immediately
original_event_get = pygame.event.get

def mock_event_get():
    """Return QUIT event to exit immediately"""
    class MockEvent:
        def __init__(self):
            self.type = pygame.QUIT
            self.key = pygame.K_ESCAPE
            self.pos = (0, 0)
    return [MockEvent()]

pygame.event.get = mock_event_get

print("Testing Grab & Sort launch from launcher...")
try:
    from modules.grab_sort.grab_sort_game import run
    print("[OK] Import successful")
    
    print("\nRunning game (will exit immediately due to mock)...")
    metrics = run("test_child")
    
    print(f"\n[OK] Game completed!")
    print(f"Metrics returned: {metrics}")
    
    # Verify metrics structure
    required_keys = ["objects_sorted", "correct", "wrong_bins", "accuracy", "rounds_completed"]
    for key in required_keys:
        if key in metrics:
            print(f"  [OK] {key}: {metrics[key]}")
        else:
            print(f"  [X] Missing key: {key}")
    
except Exception as e:
    print(f"[X] Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    # Restore original
    pygame.event.get = original_event_get
