"""
Smart Learning System - Backend API
====================================
FastAPI backend for user management, progress tracking, and AI recommendations.

Run: uvicorn backend.main:app --reload
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
import json
import os
from pathlib import Path

app = FastAPI(title="Smart Learning System API", version="1.0.0")

# CORS middleware for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data storage paths
DATA_DIR = Path("backend/data")
DATA_DIR.mkdir(exist_ok=True)

USERS_FILE = DATA_DIR / "users.json"
SESSIONS_FILE = DATA_DIR / "sessions.json"
QUESTIONS_FILE = DATA_DIR / "questions.json"


# ─── DATA MODELS ───────────────────────────────────────────

class ChildProfile(BaseModel):
    child_id: str
    name: str
    age: int
    skill_level: str = "beginner"  # beginner, intermediate, advanced
    weak_areas: List[str] = []
    created_at: str = datetime.now().isoformat()


class SessionData(BaseModel):
    session_id: str
    child_id: str
    module: str
    score: int
    accuracy: float
    duration: float
    category: Optional[str] = None
    difficulty: Optional[str] = None
    timestamp: str = datetime.now().isoformat()
    metrics: Dict = {}


class QuestionRequest(BaseModel):
    category: str
    difficulty: str = "medium"
    count: int = 10


class RecommendationRequest(BaseModel):
    child_id: str
    recent_accuracy: float
    weak_areas: List[str] = []


# ─── HELPER FUNCTIONS ──────────────────────────────────────

def load_json(filepath: Path, default=None):
    """Load JSON file or return default."""
    if filepath.exists():
        with open(filepath, 'r') as f:
            return json.load(f)
    return default or []


def save_json(filepath: Path, data):
    """Save data to JSON file."""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


# ─── AUTHENTICATION ENDPOINTS ──────────────────────────────

@app.post("/api/auth/child/login")
async def child_login(child_id: str):
    """Simple child login by ID."""
    users = load_json(USERS_FILE, [])
    user = next((u for u in users if u["child_id"] == child_id), None)
    
    if not user:
        raise HTTPException(status_code=404, detail="Child not found")
    
    return {
        "status": "success",
        "user": user
    }


@app.post("/api/auth/child/register")
async def register_child(profile: ChildProfile):
    """Register a new child profile."""
    users = load_json(USERS_FILE, [])
    
    # Check if child_id already exists
    if any(u["child_id"] == profile.child_id for u in users):
        raise HTTPException(status_code=400, detail="Child ID already exists")
    
    users.append(profile.dict())
    save_json(USERS_FILE, users)
    
    return {
        "status": "success",
        "message": "Child registered successfully",
        "child_id": profile.child_id
    }


@app.get("/api/children")
async def get_all_children():
    """Get all registered children."""
    users = load_json(USERS_FILE, [])
    return {"children": users}


@app.get("/api/children/{child_id}")
async def get_child_profile(child_id: str):
    """Get specific child profile."""
    users = load_json(USERS_FILE, [])
    user = next((u for u in users if u["child_id"] == child_id), None)
    
    if not user:
        raise HTTPException(status_code=404, detail="Child not found")
    
    return user


@app.put("/api/children/{child_id}")
async def update_child_profile(child_id: str, updates: Dict):
    """Update child profile."""
    users = load_json(USERS_FILE, [])
    user_idx = next((i for i, u in enumerate(users) if u["child_id"] == child_id), None)
    
    if user_idx is None:
        raise HTTPException(status_code=404, detail="Child not found")
    
    users[user_idx].update(updates)
    save_json(USERS_FILE, users)
    
    return {"status": "success", "user": users[user_idx]}


# ─── SESSION ENDPOINTS ─────────────────────────────────────

@app.post("/api/sessions")
async def save_session(session: SessionData):
    """Save a game session."""
    sessions = load_json(SESSIONS_FILE, [])
    sessions.append(session.dict())
    save_json(SESSIONS_FILE, sessions)
    
    # Update child's weak areas based on performance
    if session.accuracy < 0.6:
        await _update_weak_areas(session.child_id, session.category or session.module)
    
    return {
        "status": "success",
        "session_id": session.session_id
    }


@app.get("/api/sessions/{child_id}")
async def get_child_sessions(child_id: str, limit: int = 10):
    """Get recent sessions for a child."""
    sessions = load_json(SESSIONS_FILE, [])
    child_sessions = [s for s in sessions if s["child_id"] == child_id]
    child_sessions.sort(key=lambda x: x["timestamp"], reverse=True)
    
    return {
        "sessions": child_sessions[:limit],
        "total": len(child_sessions)
    }


@app.get("/api/sessions/{child_id}/stats")
async def get_child_stats(child_id: str):
    """Get aggregated statistics for a child."""
    sessions = load_json(SESSIONS_FILE, [])
    child_sessions = [s for s in sessions if s["child_id"] == child_id]
    
    if not child_sessions:
        return {
            "total_sessions": 0,
            "avg_accuracy": 0,
            "avg_score": 0,
            "modules_played": [],
            "weak_areas": []
        }
    
    total_accuracy = sum(s["accuracy"] for s in child_sessions)
    total_score = sum(s["score"] for s in child_sessions)
    modules = list(set(s["module"] for s in child_sessions))
    
    # Calculate weak areas (accuracy < 60%)
    category_performance = {}
    for s in child_sessions:
        cat = s.get("category") or s["module"]
        if cat not in category_performance:
            category_performance[cat] = []
        category_performance[cat].append(s["accuracy"])
    
    weak_areas = [
        cat for cat, accs in category_performance.items()
        if sum(accs) / len(accs) < 0.6
    ]
    
    return {
        "total_sessions": len(child_sessions),
        "avg_accuracy": round(total_accuracy / len(child_sessions), 2),
        "avg_score": round(total_score / len(child_sessions), 2),
        "modules_played": modules,
        "weak_areas": weak_areas,
        "category_performance": {
            cat: round(sum(accs) / len(accs), 2)
            for cat, accs in category_performance.items()
        }
    }


async def _update_weak_areas(child_id: str, category: str):
    """Internal function to update child's weak areas."""
    users = load_json(USERS_FILE, [])
    user_idx = next((i for i, u in enumerate(users) if u["child_id"] == child_id), None)
    
    if user_idx is not None:
        weak_areas = users[user_idx].get("weak_areas", [])
        if category not in weak_areas:
            weak_areas.append(category)
            users[user_idx]["weak_areas"] = weak_areas
            save_json(USERS_FILE, users)


# ─── QUESTION ENDPOINTS ────────────────────────────────────

@app.get("/api/questions")
async def get_questions(category: str = "colors", difficulty: str = "medium", count: int = 10):
    """Get questions for a specific category and difficulty."""
    # Load questions from assets
    questions_path = Path(f"assets/questions/{category}.json")
    
    if not questions_path.exists():
        raise HTTPException(status_code=404, detail=f"Questions for category '{category}' not found")
    
    with open(questions_path, 'r') as f:
        all_questions = json.load(f)
    
    # Filter by difficulty if available
    filtered = [q for q in all_questions if q.get("difficulty", "medium") == difficulty]
    
    if not filtered:
        filtered = all_questions  # Fallback to all questions
    
    # Return requested count
    import random
    selected = random.sample(filtered, min(count, len(filtered)))
    
    return {
        "questions": selected,
        "category": category,
        "difficulty": difficulty,
        "count": len(selected)
    }


# ─── AI RECOMMENDATION ENDPOINTS ───────────────────────────

@app.post("/api/ai/recommend")
async def get_recommendations(request: RecommendationRequest):
    """Get AI-powered recommendations for next activity."""
    # Get child's stats
    stats = await get_child_stats(request.child_id)
    
    # Adaptive difficulty logic
    if request.recent_accuracy < 0.5:
        difficulty = "easy"
        message = "Let's practice with easier questions to build confidence!"
    elif request.recent_accuracy > 0.8:
        difficulty = "hard"
        message = "Great job! Ready for a challenge?"
    else:
        difficulty = "medium"
        message = "You're doing well! Keep practicing!"
    
    # Recommend module based on weak areas
    weak_areas = stats.get("weak_areas", [])
    if weak_areas:
        recommended_module = weak_areas[0]
        focus_message = f"Focus on {recommended_module} to improve"
    else:
        recommended_module = "any"
        focus_message = "Try any module - you're doing great!"
    
    return {
        "recommended_difficulty": difficulty,
        "recommended_module": recommended_module,
        "message": message,
        "focus_message": focus_message,
        "weak_areas": weak_areas,
        "overall_performance": "excellent" if request.recent_accuracy > 0.8 else "good" if request.recent_accuracy > 0.6 else "needs_practice"
    }


@app.post("/api/ai/adapt-difficulty")
async def adapt_difficulty(child_id: str, current_difficulty: str, recent_performance: List[float]):
    """Dynamically adapt difficulty based on recent performance."""
    if not recent_performance:
        return {"difficulty": current_difficulty}
    
    avg_performance = sum(recent_performance) / len(recent_performance)
    
    # Adaptive logic
    if avg_performance < 0.4:
        new_difficulty = "easy"
    elif avg_performance < 0.6:
        new_difficulty = "medium" if current_difficulty == "hard" else "easy"
    elif avg_performance > 0.9:
        new_difficulty = "hard"
    elif avg_performance > 0.75:
        new_difficulty = "hard" if current_difficulty == "medium" else "medium"
    else:
        new_difficulty = current_difficulty
    
    return {
        "current_difficulty": current_difficulty,
        "new_difficulty": new_difficulty,
        "avg_performance": round(avg_performance, 2),
        "changed": new_difficulty != current_difficulty
    }


# ─── ANALYTICS ENDPOINTS ───────────────────────────────────

@app.get("/api/analytics/overview")
async def get_analytics_overview():
    """Get system-wide analytics."""
    users = load_json(USERS_FILE, [])
    sessions = load_json(SESSIONS_FILE, [])
    
    if not sessions:
        return {
            "total_children": len(users),
            "total_sessions": 0,
            "avg_accuracy": 0,
            "popular_modules": []
        }
    
    module_counts = {}
    for s in sessions:
        module = s["module"]
        module_counts[module] = module_counts.get(module, 0) + 1
    
    popular_modules = sorted(module_counts.items(), key=lambda x: x[1], reverse=True)
    
    return {
        "total_children": len(users),
        "total_sessions": len(sessions),
        "avg_accuracy": round(sum(s["accuracy"] for s in sessions) / len(sessions), 2),
        "popular_modules": [{"module": m, "count": c} for m, c in popular_modules[:5]]
    }


# ─── HEALTH CHECK ──────────────────────────────────────────

@app.get("/")
async def root():
    """API health check."""
    return {
        "status": "online",
        "service": "Smart Learning System API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "database": "connected",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
