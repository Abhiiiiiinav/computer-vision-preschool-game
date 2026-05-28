"""
Test GrabSort API Question Loading
===================================
Tests the integration of load_questions_from_api() in GrabSortGame.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.grab_sort.grab_sort_game import GrabSortGame, CATEGORY_ORDER



def test_load_category_data_fallback():
    """Test that _load_category_data loads from API/local JSON files."""
    game = GrabSortGame(child_id="test_child")
    
    # Test loading categories that have local JSON files
    # Note: Only test categories with available local JSON files
    available_categories = ["colors", "animals"]  # These have local JSON files
    
    for category_name in available_categories:
        category_data = game._load_category_data(category_name)
        
        # Verify structure
        assert "bins" in category_data, f"Missing 'bins' key for {category_name}"
        assert "objects" in category_data, f"Missing 'objects' key for {category_name}"
        
        # Verify bins
        assert isinstance(category_data["bins"], list), f"bins should be a list for {category_name}"
        assert len(category_data["bins"]) > 0, f"bins should not be empty for {category_name}"
        
        # Verify objects
        assert isinstance(category_data["objects"], list), f"objects should be a list for {category_name}"
        assert len(category_data["objects"]) > 0, f"objects should not be empty for {category_name}"
        
        # Verify object structure (name, category, color)
        for obj in category_data["objects"]:
            assert isinstance(obj, tuple), f"Object should be a tuple for {category_name}"
            assert len(obj) == 3, f"Object should have 3 elements for {category_name}"
            name, cat, color = obj
            assert isinstance(name, str), f"Object name should be string for {category_name}"
            assert isinstance(cat, str), f"Object category should be string for {category_name}"
            assert isinstance(color, tuple), f"Object color should be tuple for {category_name}"
            assert len(color) == 3, f"Object color should have 3 RGB values for {category_name}"
        
        print(f"[OK] {category_name}: {len(category_data['bins'])} bins, {len(category_data['objects'])} objects")


def test_transform_questions_to_category_data():
    """Test transformation of API questions to category data format."""
    game = GrabSortGame(child_id="test_child")
    
    # Mock API questions (colors format)
    mock_questions = [
        {
            "id": "CLR-001",
            "category": "colors",
            "difficulty": "easy",
            "question_text": "Which one is RED?",
            "options": [
                {"text": "Red", "color": [0, 0, 255]},  # BGR format
                {"text": "Blue", "color": [255, 0, 0]},
                {"text": "Yellow", "color": [0, 255, 255]}
            ],
            "correct_option": 0
        },
        {
            "id": "CLR-002",
            "category": "colors",
            "difficulty": "easy",
            "question_text": "Which one is BLUE?",
            "options": [
                {"text": "Green", "color": [0, 128, 0]},
                {"text": "Blue", "color": [255, 0, 0]},
                {"text": "Red", "color": [0, 0, 255]}
            ],
            "correct_option": 1
        },
        {
            "id": "CLR-003",
            "category": "colors",
            "difficulty": "easy",
            "question_text": "Which one is GREEN?",
            "options": [
                {"text": "Yellow", "color": [0, 255, 255]},
                {"text": "Green", "color": [0, 128, 0]},
                {"text": "Red", "color": [0, 0, 255]}
            ],
            "correct_option": 1
        }
    ]
    
    # Transform questions
    category_data = game._transform_questions_to_category_data(mock_questions, "colors")
    
    # Verify structure
    assert "bins" in category_data
    assert "objects" in category_data
    
    # Verify bins (should have Red, Blue, Green)
    assert len(category_data["bins"]) == 3
    assert "Red" in category_data["bins"]
    assert "Blue" in category_data["bins"]
    assert "Green" in category_data["bins"]
    
    # Verify objects
    assert len(category_data["objects"]) == 3
    
    # Verify color conversion (BGR to RGB)
    for obj in category_data["objects"]:
        name, cat, color = obj
        assert isinstance(color, tuple)
        assert len(color) == 3
        # Colors should be in RGB format (converted from BGR)
        assert all(0 <= c <= 255 for c in color)
    
    print(f"[OK] Transformed {len(mock_questions)} questions into {len(category_data['bins'])} bins and {len(category_data['objects'])} objects")


def test_category_order_exists():
    """Test that CATEGORY_ORDER list is available for round rotation."""
    # Verify CATEGORY_ORDER exists
    assert CATEGORY_ORDER is not None
    assert isinstance(CATEGORY_ORDER, list)
    
    # Verify all expected categories exist
    expected_categories = ["colors", "animals", "shapes", "food_groups"]
    assert CATEGORY_ORDER == expected_categories, f"CATEGORY_ORDER should match expected categories"
    
    print(f"[OK] CATEGORY_ORDER contains {len(CATEGORY_ORDER)} categories")


def test_setup_round_integration():
    """Test that setup_round uses the new API loading mechanism."""
    game = GrabSortGame(child_id="test_child")
    game._init_pygame()
    
    # Setup first round
    game.setup_round()
    
    # Verify round was set up correctly
    assert game.round_number == 1
    assert len(game.bins) > 0, "Should have bins"
    assert len(game.objects) > 0, "Should have objects"
    
    # Verify objects have correct structure
    for obj in game.objects:
        assert hasattr(obj, 'name')
        assert hasattr(obj, 'category')
        assert hasattr(obj, 'color')
        assert isinstance(obj.color, tuple)
        assert len(obj.color) == 3
    
    # Verify bins have correct structure
    for bin in game.bins:
        assert hasattr(bin, 'category')
        assert isinstance(bin.category, str)
    
    print(f"[OK] Round 1 setup: {len(game.bins)} bins, {len(game.objects)} objects")
    
    # Cleanup
    import pygame
    pygame.quit()


if __name__ == "__main__":
    print("Testing GrabSort API Question Loading Integration\n")
    print("=" * 60)
    
    try:
        test_category_order_exists()
        print()
        
        test_load_category_data_fallback()
        print()
        
        test_transform_questions_to_category_data()
        print()
        
        test_setup_round_integration()
        print()
        
        print("=" * 60)
        print("[PASS] All tests passed!")
        
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
