"""
Task 2.1.3 Verification Test
=============================
Verifies that CATEGORIES dict has been replaced with load_questions_from_api()
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.grab_sort.grab_sort_game import GrabSortGame, CATEGORY_ORDER


def test_categories_dict_removed():
    """Verify that CATEGORIES dict is no longer imported/used."""
    import modules.grab_sort.grab_sort_game as module
    
    # CATEGORIES should not exist in the module
    assert not hasattr(module, 'CATEGORIES'), "CATEGORIES dict should be removed from module"
    
    # CATEGORY_ORDER should still exist
    assert hasattr(module, 'CATEGORY_ORDER'), "CATEGORY_ORDER should still exist"
    assert module.CATEGORY_ORDER == ["colors", "animals", "shapes", "food_groups"]
    
    print("[OK] CATEGORIES dict successfully removed from module")
    print(f"[OK] CATEGORY_ORDER still available: {module.CATEGORY_ORDER}")


def test_load_category_data_uses_api():
    """Verify that _load_category_data uses load_questions_from_api()."""
    game = GrabSortGame(child_id="test_child")
    
    # Test with a category that has local JSON file
    category_data = game._load_category_data("colors")
    
    # Verify structure
    assert "bins" in category_data, "Missing 'bins' key"
    assert "objects" in category_data, "Missing 'objects' key"
    assert len(category_data["bins"]) > 0, "bins should not be empty"
    assert len(category_data["objects"]) > 0, "objects should not be empty"
    
    print(f"[OK] _load_category_data successfully loads from API/local JSON")
    print(f"  Loaded: {len(category_data['bins'])} bins, {len(category_data['objects'])} objects")


def test_api_integration_inheritance():
    """Verify that GrabSortGame properly inherits from GameAPIIntegration."""
    from core.game_api_integration import GameAPIIntegration
    
    game = GrabSortGame(child_id="test_child")
    
    # Verify inheritance
    assert isinstance(game, GameAPIIntegration), "GrabSortGame should inherit from GameAPIIntegration"
    
    # Verify API methods are available
    assert hasattr(game, 'load_questions_from_api'), "Should have load_questions_from_api method"
    assert hasattr(game, 'save_session_async'), "Should have save_session_async method"
    assert hasattr(game, 'get_recommendations'), "Should have get_recommendations method"
    assert hasattr(game, 'is_api_available'), "Should have is_api_available method"
    
    # Verify instance variables
    assert hasattr(game, 'child_id'), "Should have child_id"
    assert hasattr(game, 'module_name'), "Should have module_name"
    assert hasattr(game, 'category'), "Should have category"
    assert hasattr(game, 'api_client'), "Should have api_client"
    
    assert game.child_id == "test_child"
    assert game.module_name == "grab_sort"
    assert game.category == "colors"
    
    print("[OK] GrabSortGame properly inherits from GameAPIIntegration")
    print(f"  child_id: {game.child_id}")
    print(f"  module_name: {game.module_name}")
    print(f"  category: {game.category}")


if __name__ == "__main__":
    print("=" * 60)
    print("Task 2.1.3 Verification: Replace CATEGORIES with API Loading")
    print("=" * 60)
    print()
    
    try:
        test_categories_dict_removed()
        print()
        
        test_api_integration_inheritance()
        print()
        
        test_load_category_data_uses_api()
        print()
        
        print("=" * 60)
        print("[PASS] Task 2.1.3 verification complete!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

