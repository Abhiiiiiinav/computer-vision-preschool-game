"""
Test for GameAPIIntegration.__init__() method
"""

from core.game_api_integration import GameAPIIntegration
from core.api_client import get_api_client


def test_init_stores_parameters():
    """Test that __init__() stores child_id, module_name, and category."""
    # Arrange
    child_id = "test_child_001"
    module_name = "grab_sort"
    category = "colors"
    
    # Act
    integration = GameAPIIntegration(child_id, module_name, category)
    
    # Assert
    assert integration.child_id == child_id, "child_id should be stored"
    assert integration.module_name == module_name, "module_name should be stored"
    assert integration.category == category, "category should be stored"
    print("[OK] Parameters stored correctly")


def test_init_creates_api_client():
    """Test that __init__() initializes the API client singleton."""
    # Arrange
    child_id = "test_child_002"
    module_name = "reading"
    category = "words"
    
    # Act
    integration = GameAPIIntegration(child_id, module_name, category)
    
    # Assert
    assert integration.api_client is not None, "api_client should be initialized"
    assert integration.api_client == get_api_client(), "Should use singleton instance"
    print("[OK] API client singleton initialized")


def test_init_tracks_api_availability():
    """Test that __init__() sets up API availability tracking."""
    # Arrange
    child_id = "test_child_003"
    module_name = "memory_game"
    category = "memory"
    
    # Act
    integration = GameAPIIntegration(child_id, module_name, category)
    
    # Assert
    assert hasattr(integration, '_api_available'), "Should have _api_available attribute"
    assert integration._api_available is None, "Should start as None (not checked yet)"
    print("[OK] API availability tracking initialized")


def test_init_lightweight():
    """Test that __init__() is lightweight and doesn't perform heavy operations."""
    import time
    
    # Arrange
    child_id = "test_child_004"
    module_name = "pose_matching"
    category = "poses"
    
    # Act
    start_time = time.time()
    integration = GameAPIIntegration(child_id, module_name, category)
    elapsed_time = time.time() - start_time
    
    # Assert
    assert elapsed_time < 0.1, f"Init should be fast (<100ms), took {elapsed_time*1000:.2f}ms"
    print(f"[OK] Initialization is lightweight ({elapsed_time*1000:.2f}ms)")


def test_multiple_instances_share_singleton():
    """Test that multiple instances share the same API client singleton."""
    # Arrange & Act
    integration1 = GameAPIIntegration("child_001", "grab_sort", "colors")
    integration2 = GameAPIIntegration("child_002", "reading", "words")
    
    # Assert
    assert integration1.api_client is integration2.api_client, \
        "Multiple instances should share the same API client singleton"
    print("[OK] Singleton pattern works correctly")


if __name__ == "__main__":
    print("Testing GameAPIIntegration.__init__() method...\n")
    
    try:
        test_init_stores_parameters()
        test_init_creates_api_client()
        test_init_tracks_api_availability()
        test_init_lightweight()
        test_multiple_instances_share_singleton()
        
        print("\n[PASS] All tests passed!")
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
    except Exception as e:
        print(f"\n[FAIL] Unexpected error: {e}")
