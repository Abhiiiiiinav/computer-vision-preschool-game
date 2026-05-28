"""
Debug test to see where initialization hangs.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Step 1: Importing modules...")
from core.game_api_integration import GameAPIIntegration
print("GameAPIIntegration imported")

print("\nStep 2: Testing TTS...")
try:
    import pyttsx3
    print("pyttsx3 imported")
    print("Initializing TTS engine...")
    tts = pyttsx3.init()
    print("TTS engine initialized")
    tts.setProperty("rate", 145)
    print("TTS rate set")
except Exception as e:
    print(f"TTS error: {e}")

print("\nStep 3: Testing camera...")
try:
    import cv2
    print("cv2 imported")
    camera = cv2.VideoCapture(0)
    print(f"Camera opened: {camera.isOpened()}")
    if camera.isOpened():
        camera.release()
        print("Camera released")
except Exception as e:
    print(f"Camera error: {e}")

print("\nStep 4: Creating GameAPIIntegration instance...")
try:
    api_game = GameAPIIntegration(child_id="test", module_name="grab_sort", category="colors")
    print("GameAPIIntegration instance created")
except Exception as e:
    print(f"GameAPIIntegration error: {e}")
    import traceback
    traceback.print_exc()

print("\nAll steps completed!")
