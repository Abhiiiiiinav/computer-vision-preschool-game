"""
Test if TTS is blocking the game.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing TTS blocking issue...")

try:
    import pyttsx3
    print("Initializing TTS...")
    tts = pyttsx3.init()
    tts.setProperty("rate", 145)
    print("TTS initialized")
    
    print("Testing say + runAndWait...")
    tts.say("Test")
    print("Before runAndWait")
    tts.runAndWait()
    print("After runAndWait")
    
    print("TTS test completed successfully!")
    
except Exception as e:
    print(f"TTS error: {e}")
    import traceback
    traceback.print_exc()
