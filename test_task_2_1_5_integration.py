"""
Integration test for task 2.1.5: Verify save_session_async() is called correctly
"""
import sys
import time
from unittest.mock import Mock, patch, MagicMock
from modules.grab_sort.grab_sort_game import GrabSortGame


def test_save_session_async_integration():
    """Test that run() properly calls save_session_async with correct parameters"""
    
    print("Testing save_session_async() integration...")
    
    # Create a mock game instance
    child_id = "test_child_123"
    
    # Mock pygame to avoid GUI initialization
    with patch('modules.grab_sort.grab_sort_game.pygame') as mock_pygame:
        # Setup pygame mocks
        mock_pygame.init = Mock()
        mock_pygame.display.set_mode = Mock(return_value=Mock())
        mock_pygame.display.set_caption = Mock()
        mock_pygame.time.Clock = Mock(return_value=Mock(tick=Mock(return_value=16)))
        mock_pygame.font.SysFont = Mock(return_value=Mock())
        mock_pygame.QUIT = 256
        mock_pygame.KEYDOWN = 768
        mock_pygame.K_ESCAPE = 27
        mock_pygame.event.get = Mock(return_value=[])
        mock_pygame.display.flip = Mock()
        mock_pygame.quit = Mock()
        
        # Create game instance
        game = GrabSortGame(child_id)
        
        # Mock the save_session_async method to capture the call
        save_called = {'called': False, 'metrics': None, 'callback': None}
        
        def mock_save_session_async(metrics, callback=None):
            save_called['called'] = True
            save_called['metrics'] = metrics
            save_called['callback'] = callback
            print(f"[OK] save_session_async() called with metrics: {metrics}")
            if callback:
                print("[OK] Callback provided")
                # Simulate successful save
                callback({"status": "success"})
        
        game.save_session_async = mock_save_session_async
        
        # Set game to game over state immediately
        game.state = game.STATE_GAME_OVER
        game.running = False
        game.start_time = time.time() - 10  # 10 seconds ago
        game.correct = 5
        game.objects_sorted = 8
        game.wrong_bins = 3
        game.round_times = [2.5, 3.0, 2.8]
        game.round_number = 3
        
        # Run the game (will exit immediately due to running=False)
        try:
            metrics = game.run()
            
            # Verify save_session_async was called
            assert save_called['called'], "save_session_async() was not called"
            print("[OK] save_session_async() was called")
            
            # Verify metrics structure
            saved_metrics = save_called['metrics']
            assert saved_metrics is not None, "Metrics were not passed"
            print("[OK] Metrics were passed to save_session_async()")
            
            # Verify required fields
            required_fields = ['score', 'accuracy', 'duration', 'category', 'difficulty']
            for field in required_fields:
                assert field in saved_metrics, f"Missing required field: {field}"
                print(f"[OK] Metrics contain '{field}': {saved_metrics[field]}")
            
            # Verify callback was provided
            assert save_called['callback'] is not None, "Callback was not provided"
            print("[OK] Callback was provided")
            
            # Verify metrics values are reasonable
            assert isinstance(saved_metrics['score'], int), "Score should be an integer"
            assert 0.0 <= saved_metrics['accuracy'] <= 1.0, "Accuracy should be between 0.0 and 1.0"
            assert saved_metrics['duration'] >= 0, "Duration should be non-negative"
            print("[OK] Metrics values are valid")
            
            print("\n[PASS] Integration test passed! Task 2.1.5 is correctly implemented.")
            return True
            
        except Exception as e:
            print(f"[FAIL] Integration test failed: {e}")
            import traceback
            traceback.print_exc()
            return False


if __name__ == "__main__":
    success = test_save_session_async_integration()
    sys.exit(0 if success else 1)
