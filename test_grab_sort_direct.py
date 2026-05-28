"""Quick test to see if grab_sort_game.py works"""
import pygame
import sys

# Mock pygame to prevent window from hanging
class MockPygame:
    def __init__(self):
        self.QUIT = 12
        self.KEYDOWN = 2
        self.MOUSEBUTTONDOWN = 5
        self.MOUSEBUTTONUP = 6
        self.MOUSEMOTION = 4
        self.K_ESCAPE = 27
        
    def init(self):
        print("Pygame init called")
        
    def quit(self):
        print("Pygame quit called")

class MockDisplay:
    def set_mode(self, size):
        print(f"Display set_mode called with {size}")
        return MockSurface()
    
    def set_caption(self, caption):
        print(f"Caption set to: {caption}")
    
    def flip(self):
        pass

class MockSurface:
    def blit(self, *args):
        pass
    
    def get_rect(self):
        return MockRect()

class MockRect:
    def __init__(self):
        self.center = (0, 0)
        self.centerx = 0
        self.centery = 0
        self.x = 0
        self.y = 0
        self.width = 100
        self.height = 100
        self.right = 100
        self.bottom = 100

class MockFont:
    def render(self, text, antialias, color):
        surf = MockSurface()
        surf.get_rect = lambda **kwargs: MockRect()
        return surf

class MockFontModule:
    def SysFont(self, family, size, bold=False):
        return MockFont()

class MockClock:
    def tick(self, fps):
        return 16  # 16ms per frame

class MockTime:
    Clock = MockClock

class MockEvent:
    def __init__(self, type):
        self.type = type
        self.key = 27
        self.pos = (0, 0)

class MockEventModule:
    def get(self):
        # Return QUIT event to exit immediately
        return [MockEvent(12)]  # QUIT

class MockDraw:
    def rect(self, *args, **kwargs):
        pass
    
    def line(self, *args, **kwargs):
        pass

class MockMouse:
    def get_pos(self):
        return (0, 0)

# Patch pygame
mock_pygame = MockPygame()
sys.modules['pygame'].init = mock_pygame.init
sys.modules['pygame'].quit = mock_pygame.quit
sys.modules['pygame'].QUIT = mock_pygame.QUIT
sys.modules['pygame'].KEYDOWN = mock_pygame.KEYDOWN
sys.modules['pygame'].MOUSEBUTTONDOWN = mock_pygame.MOUSEBUTTONDOWN
sys.modules['pygame'].MOUSEBUTTONUP = mock_pygame.MOUSEBUTTONUP
sys.modules['pygame'].MOUSEMOTION = mock_pygame.MOUSEMOTION
sys.modules['pygame'].K_ESCAPE = mock_pygame.K_ESCAPE
sys.modules['pygame'].display = MockDisplay()
sys.modules['pygame'].font = MockFontModule()
sys.modules['pygame'].time = MockTime()
sys.modules['pygame'].event = MockEventModule()
sys.modules['pygame'].draw = MockDraw()
sys.modules['pygame'].mouse = MockMouse()
sys.modules['pygame'].Rect = MockRect

print("Testing grab_sort_game.py import...")
try:
    from modules.grab_sort.grab_sort_game import GrabSortGame
    print("[OK] Import successful")
    
    print("\nTesting game initialization...")
    game = GrabSortGame("test_child")
    print("[OK] Game object created")
    
    print("\nTesting _load_category_data...")
    data = game._load_category_data("colors")
    print(f"[OK] Category data loaded: {len(data.get('bins', []))} bins, {len(data.get('objects', []))} objects")
    
    if data.get('objects'):
        print("\nSample objects:")
        for obj in data['objects'][:3]:
            print(f"  - {obj[0]} -> {obj[1]}")
    
    print("\n[OK] All tests passed!")
    
except Exception as e:
    print(f"[X] Error: {e}")
    import traceback
    traceback.print_exc()
