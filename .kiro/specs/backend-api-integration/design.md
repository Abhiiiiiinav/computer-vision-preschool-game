# Design Document: Backend API Integration

## Overview

This feature integrates the existing FastAPI backend and API client into all six game modules (grab_sort, reading, memory_game, empathy_training, pose_matching, whos_that). The integration replaces local JSON question loading and CSV session logging with centralized API calls, adds AI-powered recommendations display in Pygame UI, and implements graceful offline fallback. The API client already handles non-blocking threading, so the focus is on minimal, consistent integration patterns across all modules while maintaining existing game functionality.

## Architecture

```mermaid
graph TD
    A[Game Module] -->|get_questions| B[API Client Singleton]
    A -->|save_session async| B
    A -->|get_recommendations| B
    B -->|HTTP Request| C[FastAPI Backend]
    C -->|Response| B
    B -->|Callback| A
    A -->|Offline Fallback| D[Local JSON Files]
    C -->|Store| E[Backend Data Storage]
    
    style A fill:#90CAF9
    style B fill:#FFE082
    style C fill:#A5D6A7
    style D fill:#FFAB91
    style E fill:#CE93D8
```

## Sequence Diagrams

### Game Initialization Flow

```mermaid
sequenceDiagram
    participant Game as Game Module
    participant API as API Client
    participant Backend as FastAPI Backend
    participant Local as Local JSON
    
    Game->>API: is_online()
    API->>Backend: GET /health
    
    alt Backend Online
        Backend-->>API: {status: "healthy"}
        API-->>Game: True
        Game->>API: get_questions(category, difficulty)
        API->>Backend: GET /api/questions
        Backend-->>API: {questions: [...]}
        API-->>Game: questions list
    else Backend Offline
        API-->>Game: False
        Game->>Local: load_local_questions()
        Local-->>Game: questions list
    end
    
    Game->>Game: initialize_game(questions)
```

### Session Save Flow (Async)

```mermaid
sequenceDiagram
    participant Game as Game Module
    participant API as API Client
    participant Thread as Background Thread
    participant Backend as FastAPI Backend
    
    Game->>Game: game_over()
    Game->>Game: calculate_metrics()
    Game->>API: save_session(metrics, callback)
    API->>Thread: spawn background thread
    Thread->>Backend: POST /api/sessions
    
    alt Save Successful
        Backend-->>Thread: {status: "success"}
        Thread->>Game: callback(result)
        Game->>Game: show_success_indicator()
    else Save Failed
        Thread->>Game: callback(None)
        Game->>Game: log_locally()
    end
    
    Note over Game: Game continues without blocking
```

### Recommendations Display Flow

```mermaid
sequenceDiagram
    participant Game as Game Module
    participant API as API Client
    participant Backend as FastAPI Backend
    participant UI as Pygame UI
    
    Game->>Game: game_over()
    Game->>API: get_recommendations(child_id, accuracy)
    API->>Backend: POST /api/ai/recommend
    Backend-->>API: {recommended_difficulty, message, ...}
    API-->>Game: recommendations dict
    Game->>UI: render_recommendations_panel(recommendations)
    UI-->>Game: display on screen
    
    Note over UI: Shows difficulty, focus areas, encouragement
```

## Components and Interfaces

### Component 1: GameAPIIntegration Mixin

**Purpose**: Reusable mixin class that provides API integration methods to game modules

**Interface**:
```python
class GameAPIIntegration:
    """Mixin providing API integration for game modules."""
    
    def __init__(self, child_id: str, module_name: str, category: str):
        """Initialize API integration.
        
        Args:
            child_id: Unique child identifier
            module_name: Name of the game module (e.g., "grab_sort")
            category: Question category for this module
        """
        pass
    
    def load_questions_from_api(self, difficulty: str = "medium", count: int = 10) -> List[Dict]:
        """Load questions from API with offline fallback.
        
        Returns:
            List of question dictionaries
        """
        pass
    
    def save_session_async(self, metrics: Dict, callback: Optional[Callable] = None) -> None:
        """Save session to API asynchronously.
        
        Args:
            metrics: Game metrics dictionary
            callback: Optional callback function when save completes
        """
        pass
    
    def get_recommendations(self) -> Optional[Dict]:
        """Get AI recommendations based on session performance.
        
        Returns:
            Recommendations dictionary or None if offline
        """
        pass
    
    def is_api_available(self) -> bool:
        """Check if API is online."""
        pass
```

**Responsibilities**:
- Initialize API client singleton
- Handle online/offline detection
- Provide fallback to local JSON files
- Manage async session saving
- Fetch AI recommendations

### Component 2: RecommendationsUI

**Purpose**: Pygame UI component for displaying AI recommendations

**Interface**:
```python
class RecommendationsUI:
    """Pygame UI component for displaying recommendations."""
    
    def __init__(self, screen: pygame.Surface, fonts: Dict):
        """Initialize recommendations UI.
        
        Args:
            screen: Pygame display surface
            fonts: Dictionary of loaded fonts
        """
        pass
    
    def render(self, recommendations: Dict, position: Tuple[int, int]) -> None:
        """Render recommendations panel on screen.
        
        Args:
            recommendations: Dict with recommended_difficulty, message, focus_message
            position: (x, y) position for panel
        """
        pass
    
    def render_stats(self, stats: Dict, position: Tuple[int, int]) -> None:
        """Render child statistics panel.
        
        Args:
            stats: Dict with total_sessions, avg_accuracy, weak_areas
            position: (x, y) position for panel
        """
        pass
```

**Responsibilities**:
- Render recommendation panels with proper styling
- Display difficulty suggestions
- Show focus areas and encouragement messages
- Render progress statistics

### Component 3: OfflineFallback

**Purpose**: Handles graceful degradation when API is unavailable

**Interface**:
```python
class OfflineFallback:
    """Handles offline fallback for API operations."""
    
    @staticmethod
    def load_local_questions(category: str, difficulty: str = "medium", count: int = 10) -> List[Dict]:
        """Load questions from local JSON files.
        
        Args:
            category: Question category
            difficulty: Difficulty level
            count: Number of questions
            
        Returns:
            List of question dictionaries
        """
        pass
    
    @staticmethod
    def save_session_locally(session_data: Dict) -> None:
        """Save session to local CSV file.
        
        Args:
            session_data: Session metrics dictionary
        """
        pass
    
    @staticmethod
    def get_local_stats(child_id: str) -> Dict:
        """Get statistics from local CSV logs.
        
        Args:
            child_id: Child identifier
            
        Returns:
            Statistics dictionary
        """
        pass
```

**Responsibilities**:
- Load questions from assets/questions/*.json
- Save sessions to local CSV files
- Calculate statistics from local logs
- Provide consistent interface with API

## Data Models

### SessionMetrics

```python
class SessionMetrics:
    """Standardized session metrics across all modules."""
    
    child_id: str
    module: str
    score: int
    accuracy: float  # 0.0 to 1.0
    duration: float  # seconds
    category: Optional[str]
    difficulty: Optional[str]
    timestamp: str  # ISO format
    metrics: Dict  # Module-specific metrics
```

**Validation Rules**:
- child_id must be non-empty string
- accuracy must be between 0.0 and 1.0
- duration must be positive
- timestamp must be valid ISO format

### Question

```python
class Question:
    """Question data structure."""
    
    question: str
    options: List[str]
    correct_answer: str
    category: str
    difficulty: str  # "easy", "medium", "hard"
    hint: Optional[str]
```

**Validation Rules**:
- question must be non-empty
- options must have at least 2 items
- correct_answer must be in options
- difficulty must be one of: "easy", "medium", "hard"

### Recommendations

```python
class Recommendations:
    """AI recommendations structure."""
    
    recommended_difficulty: str  # "easy", "medium", "hard"
    recommended_module: str
    message: str  # Encouragement message
    focus_message: str  # What to focus on
    weak_areas: List[str]
    overall_performance: str  # "excellent", "good", "needs_practice"
```

## Main Algorithm/Workflow

```mermaid
sequenceDiagram
    participant M as Game Module
    participant I as GameAPIIntegration
    participant A as API Client
    participant F as OfflineFallback
    participant U as RecommendationsUI
    
    M->>I: __init__(child_id, module, category)
    I->>A: get_api_client()
    I->>A: is_online()
    
    alt API Online
        A-->>I: True
        M->>I: load_questions_from_api()
        I->>A: get_questions(category, difficulty)
        A-->>I: questions
    else API Offline
        A-->>I: False
        M->>I: load_questions_from_api()
        I->>F: load_local_questions()
        F-->>I: questions
    end
    
    M->>M: run_game_loop()
    M->>M: calculate_metrics()
    M->>I: save_session_async(metrics)
    I->>A: save_session(async)
    
    M->>I: get_recommendations()
    I->>A: get_recommendations()
    A-->>I: recommendations
    M->>U: render(recommendations)
```

## Key Functions with Formal Specifications

### Function 1: load_questions_from_api()

```python
def load_questions_from_api(self, difficulty: str = "medium", count: int = 10) -> List[Dict]:
    """Load questions from API with offline fallback."""
    pass
```

**Preconditions:**
- `self.api_client` is initialized and not None
- `self.category` is a valid question category string
- `difficulty` is one of: "easy", "medium", "hard"
- `count` is a positive integer

**Postconditions:**
- Returns non-empty list of question dictionaries
- If API is online and successful: questions loaded from backend
- If API is offline or fails: questions loaded from local JSON files
- Each question dict contains required fields: question, options, correct_answer
- No exceptions raised (errors handled internally)

**Loop Invariants:** N/A (no loops in main logic)

### Function 2: save_session_async()

```python
def save_session_async(self, metrics: Dict, callback: Optional[Callable] = None) -> None:
    """Save session to API asynchronously."""
    pass
```

**Preconditions:**
- `metrics` is a valid dictionary containing: score, accuracy, duration
- `self.child_id` is non-empty string
- `self.module_name` is non-empty string
- `callback` is None or a callable function

**Postconditions:**
- Function returns immediately without blocking
- Background thread spawned to handle API request
- If API save succeeds: callback invoked with result (if provided)
- If API save fails: session saved to local CSV file
- No exceptions propagated to caller

**Loop Invariants:** N/A (async operation)

### Function 3: render_recommendations()

```python
def render(self, recommendations: Dict, position: Tuple[int, int]) -> None:
    """Render recommendations panel on Pygame screen."""
    pass
```

**Preconditions:**
- `self.screen` is a valid Pygame Surface
- `self.fonts` dictionary contains required font keys
- `recommendations` contains keys: recommended_difficulty, message, focus_message
- `position` is a tuple of two integers within screen bounds

**Postconditions:**
- Recommendations panel rendered on screen at specified position
- Panel includes: difficulty badge, encouragement message, focus areas
- Visual styling consistent with game theme
- No modifications to recommendations dictionary
- Screen surface modified (drawn on)

**Loop Invariants:** N/A (rendering operation)

## Algorithmic Pseudocode

### Main Integration Algorithm

```python
# Algorithm: Game Module API Integration
# Input: child_id (str), module_name (str), category (str)
# Output: Game runs with API integration and offline fallback

def integrate_game_module(child_id, module_name, category):
    # Step 1: Initialize API integration
    api_integration = GameAPIIntegration(child_id, module_name, category)
    api_client = get_api_client()
    
    # Step 2: Check API availability
    is_online = api_client.is_online()
    
    # Step 3: Load questions with fallback
    if is_online:
        questions = api_client.get_questions(category, difficulty="medium", count=10)
        if questions is None or len(questions) == 0:
            # API failed, use fallback
            questions = OfflineFallback.load_local_questions(category)
    else:
        # Offline mode
        questions = OfflineFallback.load_local_questions(category)
    
    # Step 4: Run game loop
    game_state = initialize_game(questions)
    metrics = run_game_loop(game_state)
    
    # Step 5: Save session asynchronously
    def on_save_complete(result):
        if result:
            show_cloud_sync_icon()
        else:
            show_offline_icon()
    
    api_integration.save_session_async(metrics, callback=on_save_complete)
    
    # Step 6: Get and display recommendations
    if is_online:
        recommendations = api_client.get_recommendations(
            child_id=child_id,
            recent_accuracy=metrics["accuracy"],
            weak_areas=[]
        )
        if recommendations:
            display_recommendations(recommendations)
    
    # Step 7: Show statistics
    if is_online:
        stats = api_client.get_child_stats(child_id)
    else:
        stats = OfflineFallback.get_local_stats(child_id)
    
    display_stats(stats)
```

### Question Loading Algorithm

```python
# Algorithm: Load Questions with Fallback
# Input: category (str), difficulty (str), count (int)
# Output: List of question dictionaries

def load_questions_with_fallback(category, difficulty, count):
    # Precondition: category is valid, difficulty in ["easy", "medium", "hard"], count > 0
    
    api_client = get_api_client()
    
    # Step 1: Try API first
    if api_client.is_online():
        try:
            questions = api_client.get_questions(category, difficulty, count)
            
            # Validate response
            if questions and len(questions) > 0:
                # Success - return API questions
                return questions
        except Exception as e:
            log_error(f"API request failed: {e}")
    
    # Step 2: Fallback to local files
    local_path = f"assets/questions/{category}.json"
    
    if file_exists(local_path):
        with open(local_path, 'r') as f:
            all_questions = json.load(f)
        
        # Filter by difficulty
        filtered = [q for q in all_questions if q.get("difficulty") == difficulty]
        
        if len(filtered) == 0:
            filtered = all_questions  # Use all if no matches
        
        # Shuffle and select count
        random.shuffle(filtered)
        selected = filtered[:min(count, len(filtered))]
        
        return selected
    else:
        # Last resort: return empty list or default questions
        log_error(f"No questions found for category: {category}")
        return []
    
    # Postcondition: Returns list of questions (may be empty if all sources fail)
```

### Session Save Algorithm

```python
# Algorithm: Async Session Save with Fallback
# Input: session_data (dict), callback (function or None)
# Output: None (async operation)

def save_session_async(session_data, callback):
    # Precondition: session_data contains required fields
    
    api_client = get_api_client()
    
    # Step 1: Define background task
    def background_save():
        result = None
        
        # Try API save
        if api_client.is_online():
            try:
                result = api_client._make_request(
                    "POST",
                    "/api/sessions",
                    json=session_data
                )
            except Exception as e:
                log_error(f"API save failed: {e}")
        
        # Step 2: Fallback to local save if API failed
        if result is None:
            try:
                OfflineFallback.save_session_locally(session_data)
                result = {"status": "saved_locally"}
            except Exception as e:
                log_error(f"Local save failed: {e}")
        
        # Step 3: Invoke callback
        if callback is not None:
            callback(result)
    
    # Step 4: Spawn background thread
    thread = threading.Thread(target=background_save, daemon=True)
    thread.start()
    
    # Return immediately (non-blocking)
    return
    
    # Postcondition: Function returns immediately, save happens in background
```

## Example Usage

### Example 1: Basic Integration in Game Module

```python
from core.api_client import get_api_client
from core.game_api_integration import GameAPIIntegration
from core.recommendations_ui import RecommendationsUI

class GrabSortGame(GameAPIIntegration):
    def __init__(self, child_id: str):
        # Initialize API integration
        super().__init__(
            child_id=child_id,
            module_name="grab_sort",
            category="colors"
        )
        
        self.child_id = child_id
        self.running = True
        # ... rest of game initialization
    
    def _init_pygame(self):
        # ... pygame initialization
        
        # Initialize recommendations UI
        self.recommendations_ui = RecommendationsUI(self.screen, self.fonts)
    
    def setup_round(self):
        # OLD: Load from local JSON
        # with open("assets/questions/colors.json") as f:
        #     questions = json.load(f)
        
        # NEW: Load from API with fallback
        questions = self.load_questions_from_api(difficulty="medium", count=10)
        
        # Use questions to setup game round
        # ... rest of setup logic
    
    def run(self) -> dict:
        # ... game loop
        
        # Calculate metrics
        metrics = {
            "score": self.score,
            "accuracy": self.correct / max(1, self.total_attempts),
            "duration": time.time() - self.start_time,
            "category": "colors",
            "difficulty": "medium",
            "metrics": {
                "objects_sorted": self.objects_sorted,
                "wrong_bins": self.wrong_bins
            }
        }
        
        # OLD: Save to CSV
        # with open("sessions.csv", "a") as f:
        #     writer = csv.writer(f)
        #     writer.writerow([...])
        
        # NEW: Save to API asynchronously
        def on_save(result):
            if result:
                print("✓ Session saved to cloud")
            else:
                print("✓ Session saved locally")
        
        self.save_session_async(metrics, callback=on_save)
        
        # Get and display recommendations
        if self.is_api_available():
            recommendations = self.get_recommendations()
            if recommendations:
                self._show_recommendations_screen(recommendations)
        
        return metrics
    
    def _show_recommendations_screen(self, recommendations: Dict):
        """Display recommendations after game over."""
        # Draw background
        self._draw_background()
        
        # Draw game over stats
        self._draw_game_over()
        
        # Draw recommendations panel
        self.recommendations_ui.render(
            recommendations,
            position=(Theme.WIDTH // 2 - 200, 450)
        )
        
        pygame.display.flip()
        
        # Wait for user input
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    waiting = False
```

### Example 2: Offline Fallback

```python
# When API is offline, seamlessly fall back to local files

api_integration = GameAPIIntegration("child_001", "reading", "words")

# This automatically handles offline fallback
questions = api_integration.load_questions_from_api(difficulty="easy", count=5)

# questions will be loaded from:
# 1. API if online: GET /api/questions?category=words&difficulty=easy&count=5
# 2. Local file if offline: assets/questions/words.json

# Session save also has fallback
metrics = {"score": 85, "accuracy": 0.85, "duration": 120.5}
api_integration.save_session_async(metrics)

# Session will be saved to:
# 1. API if online: POST /api/sessions
# 2. Local CSV if offline: logs/sessions_local.csv
```

### Example 3: Recommendations Display

```python
# After game ends, show AI recommendations

recommendations = api_integration.get_recommendations()

if recommendations:
    # recommendations = {
    #     "recommended_difficulty": "hard",
    #     "recommended_module": "reading",
    #     "message": "Great job! Ready for a challenge?",
    #     "focus_message": "Try any module - you're doing great!",
    #     "weak_areas": [],
    #     "overall_performance": "excellent"
    # }
    
    recommendations_ui = RecommendationsUI(screen, fonts)
    recommendations_ui.render(recommendations, position=(300, 400))
    
    # Also show progress stats
    stats = api_integration.get_child_stats()
    recommendations_ui.render_stats(stats, position=(300, 550))
```

## Correctness Properties

### Property 1: Non-Blocking Operations
**Universal Quantification**: ∀ game_module ∈ GameModules, ∀ api_call ∈ {save_session}, api_call executes without blocking game_module.main_thread

**Verification**: All API save operations use threading.Thread with daemon=True, ensuring immediate return to caller

### Property 2: Graceful Degradation
**Universal Quantification**: ∀ game_module ∈ GameModules, if API.is_online() = False, then game_module.load_questions() succeeds using local_fallback

**Verification**: load_questions_from_api() always returns valid question list, either from API or local JSON files

### Property 3: Data Consistency
**Universal Quantification**: ∀ session ∈ Sessions, session.metrics contains {score, accuracy, duration, child_id, module}

**Verification**: SessionMetrics data model enforces required fields; validation occurs before API submission

### Property 4: UI Responsiveness
**Universal Quantification**: ∀ api_operation ∈ APIOperations, api_operation.duration < 5000ms OR api_operation.is_async = True

**Verification**: API client has 5-second timeout; save operations are async; question loading has fallback

### Property 5: Minimal Code Changes
**Universal Quantification**: ∀ game_module ∈ GameModules, integration_changes ≤ 50 lines of code

**Verification**: Mixin pattern allows adding GameAPIIntegration as parent class with minimal method changes

## Error Handling

### Error Scenario 1: API Timeout

**Condition**: Backend does not respond within 5 seconds
**Response**: API client returns None; game module uses offline fallback
**Recovery**: Questions loaded from local JSON; session saved to local CSV

### Error Scenario 2: Invalid Question Data

**Condition**: API returns malformed question data (missing fields)
**Response**: Validation fails; fallback to local questions
**Recovery**: Load from assets/questions/*.json; log error for debugging

### Error Scenario 3: Network Disconnection Mid-Game

**Condition**: Network drops after game starts but before session save
**Response**: save_session_async() detects offline state in background thread
**Recovery**: Session automatically saved to local CSV file; user sees offline icon

### Error Scenario 4: Backend Returns 500 Error

**Condition**: Backend encounters internal server error
**Response**: API client catches exception; returns None
**Recovery**: Fallback to local operations; game continues normally

### Error Scenario 5: Missing Local Files

**Condition**: Both API offline AND local JSON files missing
**Response**: load_questions_from_api() returns empty list
**Recovery**: Game displays error message; suggests checking installation

## Testing Strategy

### Unit Testing Approach

Test each component in isolation with mocked dependencies:

1. **GameAPIIntegration Tests**
   - Test load_questions_from_api() with mocked API client
   - Test save_session_async() callback invocation
   - Test is_api_available() with online/offline states
   - Test get_recommendations() with various response formats

2. **RecommendationsUI Tests**
   - Test render() with different recommendation data
   - Test render_stats() with various statistics
   - Test panel positioning and sizing
   - Test font rendering and color schemes

3. **OfflineFallback Tests**
   - Test load_local_questions() with existing files
   - Test load_local_questions() with missing files
   - Test save_session_locally() CSV writing
   - Test get_local_stats() CSV reading and aggregation

### Property-Based Testing Approach

**Property Test Library**: hypothesis (Python)

1. **Property: Questions Always Loaded**
   - Generate random category, difficulty, count combinations
   - Assert load_questions_from_api() never raises exceptions
   - Assert returned list is valid (may be empty for invalid categories)

2. **Property: Session Data Integrity**
   - Generate random session metrics
   - Save via save_session_async()
   - Verify saved data matches input (check local CSV or API)

3. **Property: Recommendations Format**
   - Generate random child performance data
   - Assert get_recommendations() returns dict with required keys
   - Assert recommended_difficulty is one of: "easy", "medium", "hard"

### Integration Testing Approach

Test complete workflows with real API and local files:

1. **Online Integration Test**
   - Start backend server
   - Run game module with API integration
   - Verify questions loaded from API
   - Verify session saved to backend
   - Verify recommendations displayed

2. **Offline Integration Test**
   - Stop backend server
   - Run game module with API integration
   - Verify questions loaded from local files
   - Verify session saved to local CSV
   - Verify graceful degradation (no crashes)

3. **Transition Test**
   - Start game with API online
   - Stop backend mid-game
   - Verify session save falls back to local
   - Restart backend
   - Verify next game uses API again

## Performance Considerations

1. **API Response Time**: 5-second timeout prevents long waits; fallback ensures responsiveness
2. **Threading Overhead**: Minimal - only one background thread per session save
3. **Memory Usage**: API client singleton prevents multiple instances; questions cached per game
4. **Startup Time**: is_online() check adds ~100ms; acceptable for game initialization
5. **Local File I/O**: JSON loading is fast (<50ms); CSV appending is non-blocking

## Security Considerations

1. **Data Privacy**: Child IDs are opaque strings; no PII stored in sessions
2. **API Authentication**: Currently none (local development); add JWT tokens for production
3. **Input Validation**: All API inputs validated before submission; prevents injection attacks
4. **Local File Access**: Restricted to assets/ and logs/ directories; no arbitrary file access
5. **Error Messages**: Generic error messages shown to users; detailed logs for developers only

## Dependencies

- **FastAPI**: Backend API framework (already installed)
- **requests**: HTTP client library (already installed)
- **pygame**: Game UI framework (already installed)
- **threading**: Python standard library (built-in)
- **json**: Python standard library (built-in)
- **csv**: Python standard library (built-in)
- **uuid**: Python standard library (built-in)

**New Dependencies**: None - all required libraries already in use
