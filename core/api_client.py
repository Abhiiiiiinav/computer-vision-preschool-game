"""
API Client for Smart Learning System
=====================================
Handles all communication between Pygame frontend and FastAPI backend.
Uses threading to prevent blocking the game loop.
"""

import requests
import threading
import json
from typing import Dict, List, Optional, Callable
from datetime import datetime
import uuid


class APIClient:
    """Non-blocking API client for game integration."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.timeout = 5  # seconds
        self._session = requests.Session()
        
    # ─── HELPER METHODS ────────────────────────────────────
    
    def _make_request(self, method: str, endpoint: str, **kwargs):
        """Make HTTP request with error handling."""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self._session.request(method, url, timeout=self.timeout, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"[API] Error: {e}")
            return None
    
    def _async_request(self, method: str, endpoint: str, callback: Optional[Callable] = None, **kwargs):
        """Make async request in background thread."""
        def _request():
            result = self._make_request(method, endpoint, **kwargs)
            if callback and result:
                callback(result)
        
        thread = threading.Thread(target=_request, daemon=True)
        thread.start()
    
    # ─── AUTHENTICATION ────────────────────────────────────
    
    def login_child(self, child_id: str) -> Optional[Dict]:
        """Login child and get profile."""
        return self._make_request("POST", f"/api/auth/child/login?child_id={child_id}")
    
    def register_child(self, child_id: str, name: str, age: int) -> Optional[Dict]:
        """Register new child profile."""
        data = {
            "child_id": child_id,
            "name": name,
            "age": age,
            "skill_level": "beginner",
            "weak_areas": []
        }
        return self._make_request("POST", "/api/auth/child/register", json=data)
    
    def get_all_children(self) -> List[Dict]:
        """Get all registered children."""
        result = self._make_request("GET", "/api/children")
        return result.get("children", []) if result else []
    
    def get_child_profile(self, child_id: str) -> Optional[Dict]:
        """Get specific child profile."""
        return self._make_request("GET", f"/api/children/{child_id}")
    
    def update_child_profile(self, child_id: str, updates: Dict) -> Optional[Dict]:
        """Update child profile."""
        return self._make_request("PUT", f"/api/children/{child_id}", json=updates)
    
    # ─── SESSION MANAGEMENT ────────────────────────────────
    
    def save_session(self, child_id: str, module: str, score: int, accuracy: float, 
                    duration: float, category: Optional[str] = None, 
                    difficulty: Optional[str] = None, metrics: Dict = None,
                    callback: Optional[Callable] = None):
        """Save game session (async)."""
        session_data = {
            "session_id": str(uuid.uuid4()),
            "child_id": child_id,
            "module": module,
            "score": score,
            "accuracy": accuracy,
            "duration": duration,
            "category": category,
            "difficulty": difficulty,
            "timestamp": datetime.now().isoformat(),
            "metrics": metrics or {}
        }
        
        self._async_request("POST", "/api/sessions", json=session_data, callback=callback)
    
    def get_child_sessions(self, child_id: str, limit: int = 10) -> List[Dict]:
        """Get recent sessions for child."""
        result = self._make_request("GET", f"/api/sessions/{child_id}?limit={limit}")
        return result.get("sessions", []) if result else []
    
    def get_child_stats(self, child_id: str) -> Dict:
        """Get aggregated statistics for child."""
        result = self._make_request("GET", f"/api/sessions/{child_id}/stats")
        return result or {}
    
    # ─── QUESTIONS ─────────────────────────────────────────
    
    def get_questions(self, category: str, difficulty: str = "medium", count: int = 10) -> List[Dict]:
        """Get questions from backend."""
        params = {
            "category": category,
            "difficulty": difficulty,
            "count": count
        }
        result = self._make_request("GET", "/api/questions", params=params)
        return result.get("questions", []) if result else []
    
    # ─── AI RECOMMENDATIONS ────────────────────────────────
    
    def get_recommendations(self, child_id: str, recent_accuracy: float, 
                          weak_areas: List[str] = None) -> Dict:
        """Get AI-powered recommendations."""
        data = {
            "child_id": child_id,
            "recent_accuracy": recent_accuracy,
            "weak_areas": weak_areas or []
        }
        result = self._make_request("POST", "/api/ai/recommend", json=data)
        return result or {}
    
    def adapt_difficulty(self, child_id: str, current_difficulty: str, 
                        recent_performance: List[float]) -> Dict:
        """Get adaptive difficulty recommendation."""
        params = {
            "child_id": child_id,
            "current_difficulty": current_difficulty
        }
        result = self._make_request("POST", "/api/ai/adapt-difficulty", 
                                   params=params, json=recent_performance)
        return result or {"new_difficulty": current_difficulty}
    
    # ─── ANALYTICS ─────────────────────────────────────────
    
    def get_analytics_overview(self) -> Dict:
        """Get system-wide analytics."""
        return self._make_request("GET", "/api/analytics/overview") or {}
    
    # ─── HEALTH CHECK ──────────────────────────────────────
    
    def is_online(self) -> bool:
        """Check if API is reachable."""
        try:
            result = self._make_request("GET", "/health")
            return result is not None and result.get("status") == "healthy"
        except:
            return False


# ─── SINGLETON INSTANCE ────────────────────────────────────

_api_client = None

def get_api_client(base_url: str = "http://localhost:8000") -> APIClient:
    """Get singleton API client instance."""
    global _api_client
    if _api_client is None:
        _api_client = APIClient(base_url)
    return _api_client


# ─── USAGE EXAMPLE ─────────────────────────────────────────

if __name__ == "__main__":
    # Example usage
    api = get_api_client()
    
    # Check if API is online
    if api.is_online():
        print("✓ API is online")
        
        # Get all children
        children = api.get_all_children()
        print(f"✓ Found {len(children)} children")
        
        # Get questions
        questions = api.get_questions("colors", "easy", 5)
        print(f"✓ Loaded {len(questions)} questions")
    else:
        print("✗ API is offline")
        print("  Start backend: uvicorn backend.main:app --reload")
