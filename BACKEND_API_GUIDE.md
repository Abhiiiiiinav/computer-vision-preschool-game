# Backend API Integration Guide

## 🎯 Overview

This guide shows how to transform your local Pygame system into a connected, cloud-ready platform with AI-powered recommendations.

---

## 🏗️ Architecture

```
[Pygame Game]
     ↓
[API Client] (core/api_client.py)
     ↓
[FastAPI Backend] (backend/main.py)
     ↓
[JSON Database] (backend/data/)
```

---

## 🚀 Quick Start

### Step 1: Install Backend Dependencies

```bash
pip install -r backend/requirements.txt
```

### Step 2: Start Backend Server

```bash
uvicorn backend.main:app --reload
```

Server runs at: `http://localhost:8000`

### Step 3: Test API

Open browser: `http://localhost:8000/docs`

You'll see interactive API documentation!

---

## 📡 API Endpoints

### Authentication

#### Register Child
```http
POST /api/auth/child/register
{
  "child_id": "child_001",
  "name": "Emma",
  "age": 5
}
```

#### Login Child
```http
POST /api/auth/child/login?child_id=child_001
```

#### Get All Children
```http
GET /api/children
```

### Sessions

#### Save Session
```http
POST /api/sessions
{
  "session_id": "uuid",
  "child_id": "child_001",
  "module": "grab_sort",
  "score": 85,
  "accuracy": 0.85,
  "duration": 120.5
}
```

#### Get Child Sessions
```http
GET /api/sessions/child_001?limit=10
```

#### Get Child Statistics
```http
GET /api/sessions/child_001/stats
```

Returns:
```json
{
  "total_sessions": 15,
  "avg_accuracy": 0.78,
  "avg_score": 82,
  "modules_played": ["grab_sort", "reading", "memory_game"],
  "weak_areas": ["colors", "shapes"],
  "category_performance": {
    "colors": 0.55,
    "shapes": 0.62,
    "animals": 0.89
  }
}
```

### Questions

#### Get Questions
```http
GET /api/questions?category=colors&difficulty=medium&count=10
```

### AI Recommendations

#### Get Recommendations
```http
POST /api/ai/recommend
{
  "child_id": "child_001",
  "recent_accuracy": 0.65,
  "weak_areas": ["colors"]
}
```

Returns:
```json
{
  "recommended_difficulty": "medium",
  "recommended_module": "colors",
  "message": "You're doing well! Keep practicing!",
  "focus_message": "Focus on colors to improve",
  "weak_areas": ["colors"],
  "overall_performance": "good"
}
```

#### Adapt Difficulty
```http
POST /api/ai/adapt-difficulty?child_id=child_001&current_difficulty=medium
[0.9, 0.85, 0.92, 0.88]
```

Returns:
```json
{
  "current_difficulty": "medium",
  "new_difficulty": "hard",
  "avg_performance": 0.89,
  "changed": true
}
```

---

## 🎮 Pygame Integration

### Example: Connect Your Game

```python
from core.api_client import get_api_client

# Initialize API client
api = get_api_client()

# Check if backend is online
if api.is_online():
    print("✓ Connected to backend")
else:
    print("⚠ Backend offline - using local mode")

# At game start: Get child profile
child_id = "child_001"
profile = api.get_child_profile(child_id)

# Get AI recommendations
recommendations = api.get_recommendations(
    child_id=child_id,
    recent_accuracy=0.75,
    weak_areas=["colors"]
)

difficulty = recommendations["recommended_difficulty"]
print(f"Recommended difficulty: {difficulty}")

# Load questions from backend
questions = api.get_questions(
    category="colors",
    difficulty=difficulty,
    count=10
)

# ... play game ...

# At game end: Save session (async - doesn't block)
api.save_session(
    child_id=child_id,
    module="grab_sort",
    score=85,
    accuracy=0.85,
    duration=120.5,
    category="colors",
    difficulty="medium",
    metrics={"correct": 17, "wrong": 3}
)
```

---

## 🧠 AI Features

### 1. Adaptive Difficulty

The system automatically adjusts difficulty based on performance:

- **< 50% accuracy** → Switch to easy
- **50-80% accuracy** → Stay at medium
- **> 80% accuracy** → Switch to hard

### 2. Weakness Detection

Tracks performance per category:
- Identifies topics with < 60% accuracy
- Recommends focused practice
- Updates child profile automatically

### 3. Smart Recommendations

Suggests:
- Next module to play
- Difficulty level
- Focus areas
- Encouragement messages

---

## 📊 Analytics Dashboard (Future)

The backend provides data for:

- Progress graphs
- Accuracy trends
- Module popularity
- Weak topic detection
- Session history

**Next Step**: Build a web dashboard using this data!

---

## 🔧 Configuration

### Change API URL

```python
from core.api_client import get_api_client

# For production
api = get_api_client("https://your-api.com")
```

### Offline Mode

The API client gracefully handles offline mode:

```python
if api.is_online():
    # Use backend
    questions = api.get_questions("colors")
else:
    # Fallback to local JSON
    questions = load_local_questions("colors")
```

---

## 🚀 Deployment

### Option 1: Local Network (School)

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Access from other computers: `http://[teacher-pc-ip]:8000`

### Option 2: Cloud (Home + School)

Deploy to:
- **Heroku** (easiest)
- **AWS Lambda** (scalable)
- **Google Cloud Run** (flexible)
- **Railway** (modern)

### Option 3: Docker

```dockerfile
FROM python:3.11
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
```

---

## 📈 Benefits

### Before (Local Only)
- ❌ No user tracking
- ❌ No progress history
- ❌ Static difficulty
- ❌ No recommendations
- ❌ Single device only

### After (With Backend)
- ✅ User profiles
- ✅ Progress tracking
- ✅ Adaptive difficulty
- ✅ AI recommendations
- ✅ Multi-device ready
- ✅ Analytics dashboard
- ✅ Cloud deployment

---

## 🧪 Testing

### Test Backend

```bash
# Start backend
uvicorn backend.main:app --reload

# In another terminal
python core/api_client.py
```

### Test API Client

```python
from core.api_client import get_api_client

api = get_api_client()

# Register child
result = api.register_child("test_001", "Test Child", 5)
print(result)

# Get recommendations
rec = api.get_recommendations("test_001", 0.75)
print(rec)
```

---

## 🎯 Next Steps

1. **Week 1**: Integrate API client into existing modules
2. **Week 2**: Add progress visualization in Pygame
3. **Week 3**: Build web dashboard for teachers
4. **Week 4**: Deploy to cloud

---

## 📚 Resources

- FastAPI Docs: https://fastapi.tiangolo.com/
- API Testing: http://localhost:8000/docs
- Client Code: `core/api_client.py`
- Backend Code: `backend/main.py`

---

**Status**: ✅ Backend API Ready  
**Next**: Integrate into game modules  
**Impact**: Transforms project from local game → cloud platform
