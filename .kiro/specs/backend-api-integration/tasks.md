# Tasks: Backend API Integration

## 1. Core Integration Components

### 1.1 Create GameAPIIntegration Mixin Class
- [x] 1.1.1 Create `core/game_api_integration.py` file
- [x] 1.1.2 Implement `__init__()` method with child_id, module_name, category parameters
- [x] 1.1.3 Implement `load_questions_from_api()` method with offline fallback
- [x] 1.1.4 Implement `save_session_async()` method with callback support
- [x] 1.1.5 Implement `get_recommendations()` method
- [x] 1.1.6 Implement `is_api_available()` method
- [x] 1.1.7 Add docstrings and type hints to all methods
- [x] 1.1.8 Write unit tests for GameAPIIntegration class

### 1.2 Create OfflineFallback Utility Class
- [x] 1.2.1 Create `core/offline_fallback.py` file
- [x] 1.2.2 Implement `load_local_questions()` static method
- [x] 1.2.3 Implement `save_session_locally()` static method with CSV writing
- [x] 1.2.4 Implement `get_local_stats()` static method with CSV reading
- [x] 1.2.5 Add error handling for missing files
- [x] 1.2.6 Create logs/ directory if it doesn't exist
- [x] 1.2.7 Add docstrings and type hints
- [x] 1.2.8 Write unit tests for OfflineFallback class

### 1.3 Create RecommendationsUI Component
- [x] 1.3.1 Create `core/recommendations_ui.py` file
- [x] 1.3.2 Implement `__init__()` method with screen and fonts parameters
- [x] 1.3.3 Implement `render()` method for recommendations panel
- [x] 1.3.4 Implement `render_stats()` method for statistics panel
- [x] 1.3.5 Add difficulty badge rendering (color-coded)
- [x] 1.3.6 Add progress bar rendering for accuracy
- [x] 1.3.7 Add connection status icon rendering
- [x] 1.3.8 Add docstrings and type hints
- [x] 1.3.9 Write unit tests for RecommendationsUI class

## 2. Game Module Integration - grab_sort

### 2.1 Integrate API into grab_sort Module
- [x] 2.1.1 Add GameAPIIntegration as parent class to GrabSortGame
- [x] 2.1.2 Update `__init__()` to call super().__init__() with module parameters
- [x] 2.1.3 Replace CATEGORIES dict loading with `load_questions_from_api()`
- [x] 2.1.4 Update `setup_round()` to use API questions
- [x] 2.1.5 Update `run()` to call `save_session_async()` instead of local logging
- [x] 2.1.6 Add recommendations screen after game over
- [x] 2.1.7 Initialize RecommendationsUI in `_init_pygame()`
- [x] 2.1.8 Add `_show_recommendations_screen()` method
- [x] 2.1.9 Test grab_sort with API online
- [x] 2.1.10 Test grab_sort with API offline

## 3. Game Module Integration - reading

### 3.1 Integrate API into reading Module
- [-] 3.1.1 Add GameAPIIntegration as parent class to ReadingGame
- [ ] 3.1.2 Update `__init__()` to call super().__init__() with module parameters
- [ ] 3.1.3 Replace WORDS_EASY/MEDIUM/HARD with `load_questions_from_api()`
- [ ] 3.1.4 Update `_load_word()` to use API questions
- [ ] 3.1.5 Update `run()` to call `save_session_async()` instead of local logging
- [ ] 3.1.6 Add recommendations screen after game over
- [ ] 3.1.7 Initialize RecommendationsUI in `_init_pygame()`
- [ ] 3.1.8 Add `_show_recommendations_screen()` method
- [ ] 3.1.9 Test reading with API online
- [ ] 3.1.10 Test reading with API offline

## 4. Game Module Integration - memory_game

### 4.1 Integrate API into memory_game Module
- [ ] 4.1.1 Add GameAPIIntegration as parent class to MemoryGame
- [ ] 4.1.2 Update `__init__()` to call super().__init__() with module parameters
- [ ] 4.1.3 Update `run()` to call `save_session_async()` instead of local logging
- [ ] 4.1.4 Add recommendations screen after game over
- [ ] 4.1.5 Initialize RecommendationsUI in `_init_pygame()`
- [ ] 4.1.6 Add `_show_recommendations_screen()` method
- [ ] 4.1.7 Test memory_game with API online
- [ ] 4.1.8 Test memory_game with API offline

## 5. Game Module Integration - empathy_training

### 5.1 Integrate API into empathy_training Module
- [ ] 5.1.1 Add GameAPIIntegration as parent class to EmpathyGame
- [ ] 5.1.2 Update `__init__()` to call super().__init__() with module parameters
- [ ] 5.1.3 Replace local scenario loading with `load_questions_from_api()`
- [ ] 5.1.4 Update scenario setup to use API questions
- [ ] 5.1.5 Update `run()` to call `save_session_async()` instead of local logging
- [ ] 5.1.6 Add recommendations screen after game over
- [ ] 5.1.7 Initialize RecommendationsUI in `_init_pygame()`
- [ ] 5.1.8 Add `_show_recommendations_screen()` method
- [ ] 5.1.9 Test empathy_training with API online
- [ ] 5.1.10 Test empathy_training with API offline

## 6. Game Module Integration - pose_matching

### 6.1 Integrate API into pose_matching Module
- [ ] 6.1.1 Add GameAPIIntegration as parent class to PoseGame
- [ ] 6.1.2 Update `__init__()` to call super().__init__() with module parameters
- [ ] 6.1.3 Replace local pose data loading with `load_questions_from_api()`
- [ ] 6.1.4 Update pose setup to use API questions
- [ ] 6.1.5 Update `run()` to call `save_session_async()` instead of local logging
- [ ] 6.1.6 Add recommendations screen after game over
- [ ] 6.1.7 Initialize RecommendationsUI in `_init_pygame()`
- [ ] 6.1.8 Add `_show_recommendations_screen()` method
- [ ] 6.1.9 Test pose_matching with API online
- [ ] 6.1.10 Test pose_matching with API offline

## 7. Game Module Integration - whos_that

### 7.1 Integrate API into whos_that Module
- [ ] 7.1.1 Add GameAPIIntegration as parent class to WhosThatGame
- [ ] 7.1.2 Update `__init__()` to call super().__init__() with module parameters
- [ ] 7.1.3 Replace local character data loading with `load_questions_from_api()`
- [ ] 7.1.4 Update character setup to use API questions
- [ ] 7.1.5 Update `run()` to call `save_session_async()` instead of local logging
- [ ] 7.1.6 Add recommendations screen after game over
- [ ] 7.1.7 Initialize RecommendationsUI in `_init_pygame()`
- [ ] 7.1.8 Add `_show_recommendations_screen()` method
- [ ] 7.1.9 Test whos_that with API online
- [ ] 7.1.10 Test whos_that with API offline

## 8. Question Data Migration

### 8.1 Create API-Compatible Question Files
- [ ] 8.1.1 Create `assets/questions/colors.json` with API-compatible format
- [ ] 8.1.2 Create `assets/questions/animals.json` with API-compatible format
- [ ] 8.1.3 Create `assets/questions/shapes.json` with API-compatible format
- [ ] 8.1.4 Create `assets/questions/food_groups.json` with API-compatible format
- [ ] 8.1.5 Create `assets/questions/words.json` with API-compatible format
- [ ] 8.1.6 Create `assets/questions/emotions.json` with API-compatible format
- [ ] 8.1.7 Create `assets/questions/poses.json` with API-compatible format
- [ ] 8.1.8 Create `assets/questions/characters.json` with API-compatible format
- [ ] 8.1.9 Validate all JSON files have required fields
- [ ] 8.1.10 Add difficulty levels to all questions

## 9. Testing

### 9.1 Unit Tests
- [ ] 9.1.1 Write tests for GameAPIIntegration.load_questions_from_api()
- [ ] 9.1.2 Write tests for GameAPIIntegration.save_session_async()
- [ ] 9.1.3 Write tests for GameAPIIntegration.get_recommendations()
- [ ] 9.1.4 Write tests for OfflineFallback.load_local_questions()
- [ ] 9.1.5 Write tests for OfflineFallback.save_session_locally()
- [ ] 9.1.6 Write tests for OfflineFallback.get_local_stats()
- [ ] 9.1.7 Write tests for RecommendationsUI.render()
- [ ] 9.1.8 Write tests for RecommendationsUI.render_stats()

### 9.2 Integration Tests
- [ ] 9.2.1 Create test script for online mode (backend running)
- [ ] 9.2.2 Create test script for offline mode (backend stopped)
- [ ] 9.2.3 Create test script for online-to-offline transition
- [ ] 9.2.4 Test all 6 modules in online mode
- [ ] 9.2.5 Test all 6 modules in offline mode
- [ ] 9.2.6 Verify session data consistency
- [ ] 9.2.7 Verify recommendations display correctly
- [ ] 9.2.8 Verify statistics display correctly

### 9.3 Property-Based Tests
- [ ] 9.3.1 Write property test: load_questions never raises exceptions
- [ ] 9.3.2 Write property test: save_session always completes
- [ ] 9.3.3 Write property test: recommendations have required keys
- [ ] 9.3.4 Write property test: session data integrity maintained

## 10. Documentation

### 10.1 Code Documentation
- [ ] 10.1.1 Add docstrings to GameAPIIntegration class
- [ ] 10.1.2 Add docstrings to OfflineFallback class
- [ ] 10.1.3 Add docstrings to RecommendationsUI class
- [ ] 10.1.4 Update module README files with integration notes
- [ ] 10.1.5 Add usage examples to docstrings

### 10.2 Integration Guide
- [ ] 10.2.1 Create `INTEGRATION_GUIDE.md` file
- [ ] 10.2.2 Document step-by-step integration process
- [ ] 10.2.3 Add code examples for each integration step
- [ ] 10.2.4 Document offline fallback behavior
- [ ] 10.2.5 Add troubleshooting section
- [ ] 10.2.6 Document testing procedures

### 10.3 API Documentation
- [ ] 10.3.1 Document API endpoints used by modules
- [ ] 10.3.2 Add request/response examples
- [ ] 10.3.3 Document error codes and fallback behavior
- [ ] 10.3.4 Update BACKEND_API_GUIDE.md with integration details

## 11. UI Enhancements

### 11.1 Connection Status Indicators
- [ ] 11.1.1 Create cloud sync icon sprite/emoji
- [ ] 11.1.2 Create offline icon sprite/emoji
- [ ] 11.1.3 Add status indicator rendering to game HUD
- [ ] 11.1.4 Implement 2-second display timer
- [ ] 11.1.5 Position indicator in top-right corner

### 11.2 Loading States
- [ ] 11.2.1 Create loading spinner animation
- [ ] 11.2.2 Add "Loading questions..." message
- [ ] 11.2.3 Implement timeout handling (5 seconds)
- [ ] 11.2.4 Add smooth transition to local loading

## 12. Performance Optimization

### 12.1 Optimize API Calls
- [ ] 12.1.1 Implement question caching per game session
- [ ] 12.1.2 Add connection pooling to API client
- [ ] 12.1.3 Optimize JSON parsing for large question sets
- [ ] 12.1.4 Measure and log API response times

### 12.2 Optimize Local Fallback
- [ ] 12.2.1 Cache loaded JSON files in memory
- [ ] 12.2.2 Optimize CSV writing (batch writes)
- [ ] 12.2.3 Add file locking for concurrent access
- [ ] 12.2.4 Measure and log fallback performance

## 13. Error Handling

### 13.1 API Error Handling
- [ ] 13.1.1 Handle timeout errors gracefully
- [ ] 13.1.2 Handle network disconnection errors
- [ ] 13.1.3 Handle 500 server errors
- [ ] 13.1.4 Handle malformed response data
- [ ] 13.1.5 Log all errors for debugging

### 13.2 Fallback Error Handling
- [ ] 13.2.1 Handle missing local JSON files
- [ ] 13.2.2 Handle corrupted JSON files
- [ ] 13.2.3 Handle CSV write failures
- [ ] 13.2.4 Handle disk space errors
- [ ] 13.2.5 Display user-friendly error messages

## 14. Validation

### 14.1 Data Validation
- [ ] 14.1.1 Validate session data before API submission
- [ ] 14.1.2 Validate question data from API responses
- [ ] 14.1.3 Validate recommendations data structure
- [ ] 14.1.4 Validate statistics data structure
- [ ] 14.1.5 Add schema validation for all data models

### 14.2 Integration Validation
- [ ] 14.2.1 Verify all modules use consistent integration pattern
- [ ] 14.2.2 Verify no code duplication across modules
- [ ] 14.2.3 Verify backward compatibility maintained
- [ ] 14.2.4 Verify no regressions in existing functionality
- [ ] 14.2.5 Verify performance budget met (<200ms startup increase)

## 15. Deployment

### 15.1 Prepare for Deployment
- [ ] 15.1.1 Create deployment checklist
- [ ] 15.1.2 Update requirements.txt (if needed)
- [ ] 15.1.3 Create migration script for existing users
- [ ] 15.1.4 Test on clean installation
- [ ] 15.1.5 Create rollback plan

### 15.2 User Communication
- [ ] 15.2.1 Create release notes
- [ ] 15.2.2 Document new features for users
- [ ] 15.2.3 Create video tutorial (optional)
- [ ] 15.2.4 Update user manual
- [ ] 15.2.5 Prepare FAQ for common questions

## Task Summary

- **Total Tasks**: 15 major sections
- **Total Subtasks**: 180+ individual tasks
- **Estimated Effort**: 3-5 days for full implementation
- **Priority Order**: 
  1. Core components (Tasks 1-3)
  2. Question data migration (Task 8)
  3. Module integrations (Tasks 2-7)
  4. Testing (Task 9)
  5. Documentation (Task 10)
  6. UI enhancements (Task 11)
  7. Optimization and validation (Tasks 12-14)
  8. Deployment (Task 15)
