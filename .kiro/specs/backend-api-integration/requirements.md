# Requirements Document: Backend API Integration

## 1. Functional Requirements

### 1.1 API Client Integration
The system shall integrate the existing API client (`core/api_client.py`) into all six game modules (grab_sort, reading, memory_game, empathy_training, pose_matching, whos_that) to enable centralized backend communication.

### 1.2 Question Loading from API
Each game module shall load questions from the backend API using `api.get_questions(category, difficulty, count)` instead of loading from local JSON files.

### 1.3 Session Tracking
Each game module shall save session data to the backend API using `api.save_session()` with metrics including score, accuracy, duration, category, and module-specific data.

### 1.4 Async Session Saving
Session saving shall be non-blocking, using the API client's built-in threading to prevent game UI freezing during network operations.

### 1.5 AI Recommendations Display
After game completion, the system shall fetch and display AI-powered recommendations using `api.get_recommendations()`, showing suggested difficulty, focus areas, and encouragement messages.

### 1.6 Progress Statistics Display
The system shall display child progress statistics including total sessions, average accuracy, and weak areas in the game over screen.

### 1.7 Offline Fallback - Questions
When the backend API is unavailable, the system shall automatically fall back to loading questions from local JSON files in `assets/questions/`.

### 1.8 Offline Fallback - Session Saving
When the backend API is unavailable, the system shall automatically save session data to local CSV files in `logs/sessions_local.csv`.

### 1.9 Online Status Detection
The system shall check API availability using `api.is_online()` during game initialization to determine whether to use API or fallback mode.

### 1.10 Consistent Integration Pattern
All six game modules shall use the same integration pattern through a reusable mixin class to ensure consistency and maintainability.

## 2. Non-Functional Requirements

### 2.1 Performance - Non-Blocking Operations
All API operations shall complete without blocking the main game thread, with session saves executing asynchronously in background threads.

### 2.2 Performance - Response Time
API requests shall timeout after 5 seconds maximum, automatically triggering fallback mechanisms to maintain game responsiveness.

### 2.3 Reliability - Graceful Degradation
The system shall continue functioning normally when the backend API is offline, with no crashes or error dialogs interrupting gameplay.

### 2.4 Usability - Minimal Code Changes
Integration shall require minimal changes to existing game modules (≤50 lines per module) to reduce implementation risk and maintain code readability.

### 2.5 Usability - Visual Feedback
The system shall provide visual indicators (cloud sync icon, offline icon) to inform users of the current connection status.

### 2.6 Maintainability - Reusable Components
Integration logic shall be encapsulated in reusable components (GameAPIIntegration mixin, RecommendationsUI) to avoid code duplication across modules.

### 2.7 Data Integrity
Session data shall maintain consistency across API and local storage, with identical data structures and validation rules.

### 2.8 Compatibility
The integration shall maintain backward compatibility with existing game functionality, preserving all current features and gameplay mechanics.

## 3. Technical Requirements

### 3.1 API Client Singleton
The system shall use a singleton instance of APIClient to prevent multiple HTTP session objects and ensure efficient resource usage.

### 3.2 Threading Model
Async operations shall use Python's threading module with daemon threads to prevent blocking and ensure proper cleanup on application exit.

### 3.3 Data Validation
All session data shall be validated before API submission to ensure required fields (child_id, module, score, accuracy, duration) are present and correctly formatted.

### 3.4 Error Handling
The system shall handle all API errors gracefully (timeouts, network errors, 500 errors) without propagating exceptions to game modules.

### 3.5 File System Access
Local fallback operations shall restrict file access to designated directories (assets/questions/, logs/) for security.

### 3.6 Pygame UI Integration
Recommendations and statistics shall be rendered using Pygame surfaces and fonts, maintaining visual consistency with existing game themes.

## 4. Integration Requirements

### 4.1 Module: grab_sort
- Category: "colors", "animals", "shapes", "food_groups"
- Metrics: objects_sorted, correct, wrong_bins, accuracy, avg_time
- Integration: Add GameAPIIntegration mixin, replace JSON loading, add recommendations screen

### 4.2 Module: reading
- Category: "words"
- Metrics: score, words_completed, total_attempts, mistakes, accuracy, duration
- Integration: Add GameAPIIntegration mixin, replace JSON loading, add recommendations screen

### 4.3 Module: memory_game
- Category: "memory"
- Metrics: score, pairs_found, total_flips, levels_completed, accuracy, duration
- Integration: Add GameAPIIntegration mixin, add recommendations screen (no question loading needed)

### 4.4 Module: empathy_training
- Category: "emotions"
- Metrics: score, scenarios_completed, correct_responses, accuracy, duration
- Integration: Add GameAPIIntegration mixin, replace JSON loading, add recommendations screen

### 4.5 Module: pose_matching
- Category: "poses"
- Metrics: score, poses_matched, accuracy, avg_match_time, duration
- Integration: Add GameAPIIntegration mixin, replace JSON loading, add recommendations screen

### 4.6 Module: whos_that
- Category: "characters"
- Metrics: score, correct_guesses, total_attempts, accuracy, duration
- Integration: Add GameAPIIntegration mixin, replace JSON loading, add recommendations screen

## 5. Data Requirements

### 5.1 Session Data Structure
```python
{
    "session_id": str,  # UUID
    "child_id": str,
    "module": str,
    "score": int,
    "accuracy": float,  # 0.0 to 1.0
    "duration": float,  # seconds
    "category": str,
    "difficulty": str,  # "easy", "medium", "hard"
    "timestamp": str,  # ISO format
    "metrics": dict  # Module-specific metrics
}
```

### 5.2 Question Data Structure
```python
{
    "question": str,
    "options": List[str],
    "correct_answer": str,
    "category": str,
    "difficulty": str,
    "hint": str  # Optional
}
```

### 5.3 Recommendations Data Structure
```python
{
    "recommended_difficulty": str,
    "recommended_module": str,
    "message": str,
    "focus_message": str,
    "weak_areas": List[str],
    "overall_performance": str
}
```

### 5.4 Statistics Data Structure
```python
{
    "total_sessions": int,
    "avg_accuracy": float,
    "avg_score": float,
    "modules_played": List[str],
    "weak_areas": List[str],
    "category_performance": Dict[str, float]
}
```

## 6. UI Requirements

### 6.1 Recommendations Panel
- Display recommended difficulty with color-coded badge (green=easy, yellow=medium, red=hard)
- Show encouragement message in large, readable font
- Display focus areas and weak areas as bullet points
- Position panel below game over statistics
- Use consistent styling with game theme

### 6.2 Statistics Panel
- Display total sessions count
- Show average accuracy as percentage with progress bar
- List modules played with icons
- Highlight weak areas in warning color
- Position panel below recommendations

### 6.3 Connection Status Indicators
- Show cloud icon (☁️) when session saved to API successfully
- Show offline icon (📴) when session saved locally
- Display indicator for 2 seconds after save completes
- Position indicator in top-right corner of screen

### 6.4 Loading States
- Show "Loading questions..." message during API request
- Display spinner or animated dots
- Timeout after 5 seconds and switch to local loading
- No blocking of game initialization

## 7. Testing Requirements

### 7.1 Unit Tests
- Test GameAPIIntegration.load_questions_from_api() with mocked API
- Test GameAPIIntegration.save_session_async() callback invocation
- Test OfflineFallback.load_local_questions() with existing/missing files
- Test RecommendationsUI.render() with various data formats

### 7.2 Integration Tests
- Test complete game flow with API online
- Test complete game flow with API offline
- Test transition from online to offline mid-game
- Test session data consistency between API and local storage

### 7.3 Property-Based Tests
- Property: load_questions_from_api() never raises exceptions
- Property: save_session_async() always completes (API or local)
- Property: Recommendations contain required keys and valid values

### 7.4 Manual Testing
- Play each game module with backend running
- Play each game module with backend stopped
- Verify recommendations display correctly
- Verify statistics display correctly
- Verify visual indicators appear

## 8. Documentation Requirements

### 8.1 Code Documentation
- Add docstrings to all new classes and methods
- Document integration pattern in module README files
- Include usage examples in docstrings

### 8.2 Integration Guide
- Create INTEGRATION_GUIDE.md with step-by-step instructions
- Document how to add API integration to new modules
- Include troubleshooting section for common issues

### 8.3 API Documentation
- Document all API endpoints used by game modules
- Include request/response examples
- Document error codes and fallback behavior

## 9. Acceptance Criteria

### 9.1 All Modules Integrated
All six game modules (grab_sort, reading, memory_game, empathy_training, pose_matching, whos_that) successfully load questions from API and save sessions.

### 9.2 Offline Mode Works
All modules function correctly when backend is offline, using local JSON files and CSV logging without errors or crashes.

### 9.3 Recommendations Display
AI recommendations are fetched and displayed after game completion with proper formatting and styling.

### 9.4 Non-Blocking Operations
Session saving does not freeze or slow down game UI; games remain responsive during all API operations.

### 9.5 Minimal Code Changes
Each module integration requires ≤50 lines of code changes, maintaining readability and existing functionality.

### 9.6 Visual Feedback
Connection status indicators (cloud/offline icons) appear correctly after session saves.

### 9.7 Data Consistency
Session data saved via API matches data saved locally; statistics calculations are identical.

### 9.8 No Regressions
All existing game functionality continues to work; no features are broken by integration.

## 10. Constraints

### 10.1 Backward Compatibility
Must maintain compatibility with existing local JSON question files and CSV session logs for users without backend access.

### 10.2 No New Dependencies
Integration shall not require installing additional Python packages beyond those already in use.

### 10.3 Existing API Contract
Must use existing API endpoints without modifications; backend API remains unchanged.

### 10.4 Pygame Compatibility
UI components must work with existing Pygame version and rendering pipeline.

### 10.5 Performance Budget
API integration shall not increase game startup time by more than 200ms.

## 11. Assumptions

### 11.1 Backend Availability
Backend API may be unavailable; offline fallback is a primary use case, not an edge case.

### 11.2 Network Reliability
Network connections may be slow or intermittent; timeouts and fallbacks are essential.

### 11.3 Local File Access
Game has read/write access to assets/ and logs/ directories.

### 11.4 Child ID Availability
Child ID is provided to game modules at initialization (from launcher or login screen).

### 11.5 Question File Format
Local JSON question files follow the same structure as API responses.

## 12. Dependencies

### 12.1 Existing Components
- FastAPI backend (backend/main.py) - must be running for online mode
- API client (core/api_client.py) - already implemented with threading
- Question files (assets/questions/*.json) - required for offline fallback
- Game modules (modules/*/\*_game.py) - target integration points

### 12.2 External Services
- Backend API server (http://localhost:8000) - optional, graceful degradation if unavailable

### 12.3 File System
- assets/questions/ directory with JSON files
- logs/ directory for local session CSV files (created if missing)
