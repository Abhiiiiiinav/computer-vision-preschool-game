"""
Task 2.1.4 Verification Test
=============================
Verifies that setup_round() properly uses API questions loaded via _load_category_data()
"""

import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.grab_sort.grab_sort_game import GrabSortGame, CATEGORY_ORDER


def test_setup_round_calls_load_category_data():
    """Verify that setup_round() calls _load_category_data() with correct category."""
    
    # Mock pygame to avoid window creation
    with patch('modules.grab_sort.grab_sort_game.pygame'):
        game = GrabSortGame(child_id="test_child")
        
        # Mock _load_category_data to track calls
        original_load = game._load_category_data
        call_tracker = []
        
        def mock_load(category_name):
            call_tracker.append(category_name)
            # Return valid category data
            return {
                "bins": ["Red", "Blue", "Green"],
                "objects": [
                    ("Apple", "Red", (255, 0, 0)),
                    ("Sky", "Blue", (0, 0, 255)),
                    ("Grass", "Green", (0, 255, 0))
                ]
            }
        
        game._load_category_data = mock_load
        
        # Call setup_round
        game.setup_round()
        
        # Verify _load_category_data was called
        assert len(call_tracker) == 1, "setup_round should call _load_category_data once"
        
        # Verify correct category was used (first in CATEGORY_ORDER)
        expected_category = CATEGORY_ORDER[0]
        assert call_tracker[0] == expected_category, f"Expected category '{expected_category}', got '{call_tracker[0]}'"
        
        print(f"[OK] setup_round() calls _load_category_data() with category: {call_tracker[0]}")


def test_setup_round_creates_bins_from_api_data():
    """Verify that setup_round() creates bins from API-loaded data."""
    
    with patch('modules.grab_sort.grab_sort_game.pygame'):
        game = GrabSortGame(child_id="test_child")
        
        # Mock _load_category_data to return specific data
        def mock_load(category_name):
            return {
                "bins": ["Red", "Blue", "Green"],
                "objects": [
                    ("Apple", "Red", (255, 0, 0)),
                    ("Sky", "Blue", (0, 0, 255)),
                    ("Grass", "Green", (0, 255, 0)),
                    ("Fire", "Red", (255, 100, 0)),
                    ("Ocean", "Blue", (0, 100, 255))
                ]
            }
        
        game._load_category_data = mock_load
        
        # Call setup_round
        game.setup_round()
        
        # Verify bins were created
        assert len(game.bins) == 3, f"Expected 3 bins, got {len(game.bins)}"
        
        # Verify bin categories match API data
        bin_categories = [bin.category for bin in game.bins]
        assert bin_categories == ["Red", "Blue", "Green"], f"Bin categories don't match: {bin_categories}"
        
        print(f"[OK] setup_round() creates bins from API data: {bin_categories}")


def test_setup_round_creates_objects_from_api_data():
    """Verify that setup_round() creates objects from API-loaded data."""
    
    with patch('modules.grab_sort.grab_sort_game.pygame'):
        game = GrabSortGame(child_id="test_child")
        
        # Mock _load_category_data to return specific data
        def mock_load(category_name):
            return {
                "bins": ["Red", "Blue", "Green"],
                "objects": [
                    ("Apple", "Red", (255, 0, 0)),
                    ("Sky", "Blue", (0, 0, 255)),
                    ("Grass", "Green", (0, 255, 0)),
                    ("Fire", "Red", (255, 100, 0)),
                    ("Ocean", "Blue", (0, 100, 255))
                ]
            }
        
        game._load_category_data = mock_load
        
        # Call setup_round
        game.setup_round()
        
        # Verify objects were created (should be 3 objects)
        assert len(game.objects) == 3, f"Expected 3 objects, got {len(game.objects)}"
        
        # Verify objects have correct properties
        for obj in game.objects:
            assert obj.name is not None, "Object should have a name"
            assert obj.category is not None, "Object should have a category"
            assert obj.color is not None, "Object should have a color"
            assert obj.category in ["Red", "Blue", "Green"], f"Object category '{obj.category}' not in bins"
        
        print(f"[OK] setup_round() creates {len(game.objects)} objects from API data")
        print(f"  Objects: {[(obj.name, obj.category) for obj in game.objects]}")


def test_setup_round_rotates_categories():
    """Verify that setup_round() rotates through categories across multiple rounds."""
    
    with patch('modules.grab_sort.grab_sort_game.pygame'):
        game = GrabSortGame(child_id="test_child")
        
        # Track which categories are loaded
        loaded_categories = []
        
        def mock_load(category_name):
            loaded_categories.append(category_name)
            return {
                "bins": ["Cat1", "Cat2"],
                "objects": [
                    ("Obj1", "Cat1", (255, 0, 0)),
                    ("Obj2", "Cat2", (0, 0, 255)),
                    ("Obj3", "Cat1", (255, 100, 0))
                ]
            }
        
        game._load_category_data = mock_load
        
        # Call setup_round multiple times
        for i in range(len(CATEGORY_ORDER) + 2):  # Test rotation
            game.setup_round()
        
        # Verify categories rotate correctly
        expected_categories = CATEGORY_ORDER * 2  # Should cycle through twice
        expected_categories = expected_categories[:len(loaded_categories)]
        
        assert loaded_categories == expected_categories, \
            f"Category rotation incorrect.\nExpected: {expected_categories}\nGot: {loaded_categories}"
        
        print(f"[OK] setup_round() rotates through categories correctly")
        print(f"  Category order: {loaded_categories}")


def test_setup_round_handles_empty_api_response():
    """Verify that setup_round() handles empty API responses gracefully."""
    
    with patch('modules.grab_sort.grab_sort_game.pygame'):
        game = GrabSortGame(child_id="test_child")
        
        # Mock _load_category_data to return empty objects
        def mock_load(category_name):
            return {
                "bins": ["Category A", "Category B"],
                "objects": []  # Empty objects list
            }
        
        game._load_category_data = mock_load
        
        # Call setup_round - should not crash
        try:
            game.setup_round()
            
            # Verify bins were created
            assert len(game.bins) == 2, "Should create default bins"
            
            # Verify objects list is empty
            assert len(game.objects) == 0, "Objects should be empty when API returns no data"
            
            print(f"[OK] setup_round() handles empty API response gracefully")
            print(f"  Created {len(game.bins)} bins, {len(game.objects)} objects")
            
        except Exception as e:
            raise AssertionError(f"setup_round() should not crash on empty API response: {e}")


def test_setup_round_updates_category_per_round():
    """Verify that setup_round() updates self.category for each round."""
    
    with patch('modules.grab_sort.grab_sort_game.pygame'):
        game = GrabSortGame(child_id="test_child")
        
        # Initial category should be "colors" (from __init__)
        assert game.category == "colors", f"Initial category should be 'colors', got '{game.category}'"
        
        # Mock _load_category_data to track category updates
        def mock_load(category_name):
            # This should update self.category internally
            game.category = category_name
            return {
                "bins": ["Cat1", "Cat2"],
                "objects": [("Obj1", "Cat1", (255, 0, 0))]
            }
        
        original_load = game._load_category_data
        game._load_category_data = mock_load
        
        # Call setup_round for first round
        game.setup_round()
        expected_category_1 = CATEGORY_ORDER[0]
        assert game.category == expected_category_1, \
            f"After round 1, category should be '{expected_category_1}', got '{game.category}'"
        
        # Call setup_round for second round
        game.setup_round()
        expected_category_2 = CATEGORY_ORDER[1]
        assert game.category == expected_category_2, \
            f"After round 2, category should be '{expected_category_2}', got '{game.category}'"
        
        print(f"[OK] setup_round() updates category per round")
        print(f"  Round 1: {expected_category_1}")
        print(f"  Round 2: {expected_category_2}")


if __name__ == "__main__":
    print("=" * 70)
    print("Task 2.1.4 Verification: Update setup_round() to use API questions")
    print("=" * 70)
    print()
    
    try:
        test_setup_round_calls_load_category_data()
        print()
        
        test_setup_round_creates_bins_from_api_data()
        print()
        
        test_setup_round_creates_objects_from_api_data()
        print()
        
        test_setup_round_rotates_categories()
        print()
        
        test_setup_round_handles_empty_api_response()
        print()
        
        test_setup_round_updates_category_per_round()
        print()
        
        print("=" * 70)
        print("[PASS] Task 2.1.4 verification complete!")
        print("=" * 70)
        
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
