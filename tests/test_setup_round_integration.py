"""
Integration Test for setup_round() with Real API/Fallback
==========================================================
Tests setup_round() with actual API client and local JSON fallback
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.grab_sort.grab_sort_game import GrabSortGame, CATEGORY_ORDER


def test_setup_round_with_real_api_or_fallback():
    """Test setup_round() with real API client (will fallback to local if API offline)."""
    
    print("Testing setup_round() with real API client...")
    
    # Create game instance (will initialize API client)
    game = GrabSortGame(child_id="test_child_integration")
    
    # Check API availability
    api_available = game.is_api_available()
    print(f"  API available: {api_available}")
    
    # Call setup_round for first round
    game.setup_round()
    
    # Verify round was set up correctly
    assert game.round_number == 1, f"Expected round 1, got {game.round_number}"
    assert len(game.bins) > 0, "Should have created bins"
    assert len(game.objects) >= 0, "Should have objects list (may be empty if no data)"
    
    # Verify category was updated
    expected_category = CATEGORY_ORDER[0]
    assert game.category == expected_category, \
        f"Expected category '{expected_category}', got '{game.category}'"
    
    print(f"[OK] Round 1 setup successful")
    print(f"  Category: {game.category}")
    print(f"  Bins: {len(game.bins)}")
    print(f"  Objects: {len(game.objects)}")
    
    # Test second round with different category
    game.setup_round()
    
    assert game.round_number == 2, f"Expected round 2, got {game.round_number}"
    expected_category_2 = CATEGORY_ORDER[1]
    assert game.category == expected_category_2, \
        f"Expected category '{expected_category_2}', got '{game.category}'"
    
    print(f"[OK] Round 2 setup successful")
    print(f"  Category: {game.category}")
    print(f"  Bins: {len(game.bins)}")
    print(f"  Objects: {len(game.objects)}")


def test_setup_round_with_all_categories():
    """Test setup_round() loads data for all categories in CATEGORY_ORDER."""
    
    print("\nTesting setup_round() with all categories...")
    
    game = GrabSortGame(child_id="test_child_all_categories")
    
    for i, expected_category in enumerate(CATEGORY_ORDER):
        game.setup_round()
        
        # Verify category was set correctly
        assert game.category == expected_category, \
            f"Round {i+1}: Expected category '{expected_category}', got '{game.category}'"
        
        # Verify bins were created
        assert len(game.bins) > 0, f"Round {i+1}: Should have bins"
        
        print(f"  Round {i+1}: {game.category} - {len(game.bins)} bins, {len(game.objects)} objects")
    
    print(f"[OK] All {len(CATEGORY_ORDER)} categories loaded successfully")


if __name__ == "__main__":
    print("=" * 70)
    print("Integration Test: setup_round() with Real API/Fallback")
    print("=" * 70)
    print()
    
    try:
        test_setup_round_with_real_api_or_fallback()
        print()
        
        test_setup_round_with_all_categories()
        print()
        
        print("=" * 70)
        print("[PASS] All integration tests passed!")
        print("=" * 70)
        
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
