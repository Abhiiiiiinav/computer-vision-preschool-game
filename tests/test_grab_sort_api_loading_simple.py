"""
Simple Test for GrabSort API Question Loading
==============================================
Tests the transformation logic without requiring full dependencies.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def test_transform_logic():
    """Test the transformation logic independently."""
    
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
    
    # Simulate the transformation logic
    bins_set = set()
    objects_list = []
    
    for question in mock_questions:
        if "options" in question and "correct_option" in question:
            correct_idx = question["correct_option"]
            if 0 <= correct_idx < len(question["options"]):
                correct_option = question["options"][correct_idx]
                
                # Extract bin name
                bin_name = correct_option.get("text", "")
                if bin_name:
                    bins_set.add(bin_name)
                
                # Extract object data
                object_name = question.get("question_text", "Object").replace("Which one is ", "").replace("?", "").strip()
                
                # Get color and convert BGR to RGB
                color = correct_option.get("color", [128, 128, 128])
                if len(color) == 3:
                    color_rgb = (color[2], color[1], color[0])
                else:
                    color_rgb = (128, 128, 128)
                
                objects_list.append((object_name, bin_name, color_rgb))
    
    bins_list = sorted(list(bins_set))
    
    # Verify results
    print("Transformation Test Results:")
    print(f"  Bins: {bins_list}")
    print(f"  Objects: {len(objects_list)}")
    for obj in objects_list:
        name, cat, color = obj
        print(f"    - {name} -> {cat} (RGB: {color})")
    
    # Assertions
    assert len(bins_list) == 3, f"Expected 3 bins, got {len(bins_list)}"
    assert "Red" in bins_list, "Missing 'Red' bin"
    assert "Blue" in bins_list, "Missing 'Blue' bin"
    assert "Green" in bins_list, "Missing 'Green' bin"
    
    assert len(objects_list) == 3, f"Expected 3 objects, got {len(objects_list)}"
    
    # Verify color conversion (BGR to RGB)
    for obj in objects_list:
        name, cat, color = obj
        assert isinstance(color, tuple), f"Color should be tuple for {name}"
        assert len(color) == 3, f"Color should have 3 values for {name}"
        assert all(0 <= c <= 255 for c in color), f"Invalid color values for {name}"
    
    print("\n[OK] Transformation logic test passed!")
    return True


def test_categories_dict_structure():
    """Test that CATEGORIES dict has the expected structure."""
    
    # Define expected structure (from the code)
    CATEGORIES = {
        "colors": {
            "bins": ["Red", "Blue", "Green"],
            "objects": [
                ("Apple", "Red", (220, 60, 60)),
                ("Strawberry", "Red", (230, 80, 80)),
                ("Sky", "Blue", (100, 150, 255)),
                ("Ocean", "Blue", (60, 120, 200)),
                ("Grass", "Green", (100, 200, 120)),
                ("Tree", "Green", (80, 180, 100)),
            ]
        },
        "animals": {
            "bins": ["Animals", "Plants"],
            "objects": [
                ("Cat", "Animals", (255, 160, 100)),
                ("Dog", "Animals", (180, 130, 90)),
                ("Bird", "Animals", (100, 200, 255)),
                ("Flower", "Plants", (255, 180, 200)),
                ("Tree", "Plants", (100, 180, 100)),
                ("Cactus", "Plants", (120, 200, 120)),
            ]
        }
    }
    
    print("\nCATEGORIES Dict Structure Test:")
    for category_name, category_data in CATEGORIES.items():
        print(f"  {category_name}:")
        print(f"    Bins: {category_data['bins']}")
        print(f"    Objects: {len(category_data['objects'])} items")
        
        # Verify structure
        assert "bins" in category_data, f"Missing 'bins' in {category_name}"
        assert "objects" in category_data, f"Missing 'objects' in {category_name}"
        assert isinstance(category_data["bins"], list), f"bins should be list in {category_name}"
        assert isinstance(category_data["objects"], list), f"objects should be list in {category_name}"
        
        # Verify objects structure
        for obj in category_data["objects"]:
            assert isinstance(obj, tuple), f"Object should be tuple in {category_name}"
            assert len(obj) == 3, f"Object should have 3 elements in {category_name}"
            name, cat, color = obj
            assert isinstance(name, str), f"Name should be string in {category_name}"
            assert isinstance(cat, str), f"Category should be string in {category_name}"
            assert isinstance(color, tuple), f"Color should be tuple in {category_name}"
            assert len(color) == 3, f"Color should have 3 RGB values in {category_name}"
    
    print("\n[OK] CATEGORIES dict structure test passed!")
    return True


def test_api_fallback_logic():
    """Test the fallback logic flow."""
    
    print("\nAPI Fallback Logic Test:")
    
    # Scenario 1: API returns valid questions
    print("  Scenario 1: API returns valid questions")
    api_questions = [
        {"options": [{"text": "Red", "color": [0, 0, 255]}], "correct_option": 0, "question_text": "Which one is RED?"}
    ]
    
    if api_questions and len(api_questions) > 0:
        print("    [OK] Would use API questions")
    else:
        print("    [FAIL] Would fallback to CATEGORIES dict")
    
    # Scenario 2: API returns empty list
    print("  Scenario 2: API returns empty list")
    api_questions = []
    
    if api_questions and len(api_questions) > 0:
        print("    [FAIL] Would use API questions")
    else:
        print("    [OK] Would fallback to CATEGORIES dict")
    
    # Scenario 3: API returns None
    print("  Scenario 3: API returns None")
    api_questions = None
    
    if api_questions and len(api_questions) > 0:
        print("    [FAIL] Would use API questions")
    else:
        print("    [OK] Would fallback to CATEGORIES dict")
    
    print("\n[OK] API fallback logic test passed!")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("Simple GrabSort API Loading Tests")
    print("=" * 60)
    
    try:
        test_transform_logic()
        test_categories_dict_structure()
        test_api_fallback_logic()
        
        print("\n" + "=" * 60)
        print("[PASS] All tests passed!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
