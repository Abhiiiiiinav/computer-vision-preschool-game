"""
Game API Integration Mixin
===========================
Provides API integration methods for all game modules.
Handles online/offline detection, question loading, session saving, and recommendations.
"""

from typing import Dict, List, Optional, Callable
from core.api_client import get_api_client


class GameAPIIntegration:
    """Mixin class providing API integration for game modules."""
    
    def __init__(self, child_id: str, module_name: str, category: str):
        """Initialize API integration.
        
        Args:
            child_id: Unique child identifier
            module_name: Name of the game module (e.g., "grab_sort")
            category: Question category for this module
        """
        # Store instance variables
        self.child_id = child_id
        self.module_name = module_name
        self.category = category
        
        # Initialize API client singleton
        self.api_client = get_api_client()
        
        # Track API availability state
        self._api_available = None  # None = not checked yet, True/False = checked
    
    def load_questions_from_api(self, difficulty: str = "medium", count: int = 10) -> List[Dict]:
        """Load questions from API with offline fallback.

        Args:
            difficulty: Difficulty level ("easy", "medium", "hard")
            count: Number of questions to load

        Returns:
            List of question dictionaries (may be empty if all sources fail)
        """
        import json
        import random
        import os

        questions = []

        # Step 1: Try to load from API first
        try:
            if self.api_client.is_online():
                api_questions = self.api_client.get_questions(
                    category=self.category,
                    difficulty=difficulty,
                    count=count
                )

                # Validate API response
                if api_questions and len(api_questions) > 0:
                    print(f"[API] Loaded {len(api_questions)} questions from API")
                    return api_questions
                else:
                    print(f"[API] No questions returned from API, falling back to local")
        except Exception as e:
            print(f"[API] Error loading from API: {e}, falling back to local")

        # Step 2: Fallback to local JSON files
        try:
            local_path = f"assets/questions/{self.category}.json"

            if os.path.exists(local_path):
                with open(local_path, 'r', encoding='utf-8') as f:
                    all_questions = json.load(f)

                # Filter by difficulty
                filtered = [q for q in all_questions if q.get("difficulty") == difficulty]

                # If no questions match the difficulty, use all questions
                if len(filtered) == 0:
                    print(f"[Fallback] No {difficulty} questions found, using all difficulties")
                    filtered = all_questions

                # Shuffle and select the requested count
                random.shuffle(filtered)
                questions = filtered[:min(count, len(filtered))]

                print(f"[Fallback] Loaded {len(questions)} questions from local file")
                return questions
            else:
                print(f"[Fallback] Local file not found: {local_path}")
        except Exception as e:
            print(f"[Fallback] Error loading from local file: {e}")

        # Step 3: Return empty list if all sources fail (never raise exception)
        print(f"[Warning] No questions loaded for category '{self.category}'")
        return []

    
    def save_session_async(self, metrics: Dict, callback: Optional[Callable] = None) -> None:
        """Save session to API asynchronously.
        
        Args:
            metrics: Game metrics dictionary containing score, accuracy, duration, etc.
            callback: Optional callback function invoked when save completes
        """
        import threading
        import uuid
        from datetime import datetime
        
        def background_save():
            """Background thread function to save session."""
            result = None
            
            # Prepare session data
            session_data = {
                "session_id": str(uuid.uuid4()),
                "child_id": self.child_id,
                "module": self.module_name,
                "timestamp": datetime.now().isoformat(),
                **metrics  # Include all metrics from the game
            }
            
            # Try API save first
            try:
                if self.api_client.is_online():
                    result = self.api_client.save_session(session_data)
                    if result:
                        print(f"[API] Session saved to API successfully")
            except Exception as e:
                print(f"[API] Error saving to API: {e}")
            
            # Fallback to local save if API failed
            if result is None:
                try:
                    self._save_session_locally(session_data)
                    result = {"status": "saved_locally"}
                    print(f"[Fallback] Session saved locally")
                except Exception as e:
                    print(f"[Fallback] Error saving locally: {e}")
            
            # Invoke callback if provided
            if callback is not None:
                try:
                    callback(result)
                except Exception as e:
                    print(f"[Callback] Error in callback: {e}")
        
        # Spawn background thread (daemon=True ensures it doesn't block exit)
        thread = threading.Thread(target=background_save, daemon=True)
        thread.start()
    
    def _save_session_locally(self, session_data: Dict) -> None:
        """Save session to local CSV file (fallback).
        
        Args:
            session_data: Session data dictionary
        """
        import csv
        import os
        
        # Ensure logs directory exists
        os.makedirs("logs", exist_ok=True)
        
        csv_path = "logs/sessions_local.csv"
        file_exists = os.path.exists(csv_path)
        
        # Write to CSV
        with open(csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=session_data.keys())
            
            # Write header if file is new
            if not file_exists:
                writer.writeheader()
            
            writer.writerow(session_data)
    
    def get_recommendations(self) -> Optional[Dict]:
        """Get AI recommendations based on session performance.
        
        Returns:
            Recommendations dictionary or None if offline
        """
        try:
            if self.api_client.is_online():
                # Get recent session metrics for this child
                recommendations = self.api_client.get_recommendations(
                    child_id=self.child_id,
                    recent_accuracy=0.0,  # Will be calculated by backend
                    weak_areas=[]
                )
                
                if recommendations:
                    print(f"[API] Recommendations fetched successfully")
                    return recommendations
                else:
                    print(f"[API] No recommendations available")
            else:
                print(f"[API] API offline, recommendations not available")
        except Exception as e:
            print(f"[API] Error fetching recommendations: {e}")
        
        return None
    
    def is_api_available(self) -> bool:
        """Check if API is online.
        
        Returns:
            True if API is reachable, False otherwise
        """
        # Cache the result to avoid repeated checks
        if self._api_available is None:
            self._api_available = self.api_client.is_online()
        
        return self._api_available
