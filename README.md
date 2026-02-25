# 🎯 Interactive Vision-Based Educational Game System

**An OpenCV-powered ball-throwing game that makes learning fun for kindergarten children (ages 4–6)**

## 📋 Project Overview

This system uses computer vision to create an interactive educational game where children throw a physical ball at a projected grid to answer questions. The camera detects the ball's impact position, maps it to a grid cell (answer option), and provides instant audio-visual feedback.

### Learning Categories
- 🎨 **Colors** — Primary, secondary, and mixed colors
- 🐾 **Animals** — Domestic, wild, and aquatic animals
- 🍎 **Fruits** — Common and seasonal fruits
- 🥕 **Vegetables** — Common and leafy vegetables

## 🎯 Success Metrics

| Metric | Target |
|---|---|
| Ball detection accuracy | ≥ 90% |
| Grid selection accuracy | ≥ 85% |
| End-to-end latency | < 200 ms |
| Sustained FPS | ≥ 30 FPS @ 720p |
| Test code coverage | ≥ 80% |

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **Computer Vision:** OpenCV (`opencv-python`)
- **Numerical Computing:** NumPy
- **Image Utilities:** imutils
- **Audio:** Pygame
- **Testing:** pytest

## 📁 Project Structure

```
├── src/                        # Source code
│   ├── camera/                 # Camera capture & management
│   ├── detection/              # Ball detection & tracking
│   ├── calibration/            # Homography & coordinate mapping
│   ├── game/                   # Game engine, questions, scoring
│   ├── ui/                     # UI rendering & feedback
│   └── utils/                  # Shared utilities
├── config/                     # Configuration files
├── assets/                     # Images, sounds, fonts
│   ├── images/
│   ├── sounds/
│   └── fonts/
├── tests/                      # Test suite (pytest)
├── docs/                       # Documentation
│   ├── templates/              # SRS, Design Doc, Test Plan
│   ├── references/             # Research papers & links
│   └── diagrams/               # UML & architecture diagrams
├── README.md
├── HARDWARE.md
├── requirements.txt
└── .gitignore
```

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repo-url>
cd Smart_Learning_system_for_Early_Education
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify Camera
```bash
python src/main.py --test-camera
```

### 5. Run the Game
```bash
python src/main.py
```

## 📅 Project Timeline

| Phase | Days | Focus |
|---|---|---|
| Phase 1 – Kickoff & Foundations | 1–7 | Scope, tools, literature, feasibility |
| Phase 2 – Architecture & Design | 8–14 | UML, system design, calibration plan |
| Phase 3 – Vision Core | 15–28 | Camera, detection, tracking pipeline |
| Phase 4 – Calibration & Grid | 29–42 | Homography, mapping, grid logic |
| Phase 5 – Game Logic & UX | 43–56 | Question engine, scoring, UI/UX, audio |
| Phase 6 – Testing & Optimization | 57–70 | QA, stress tests, performance tuning |
| Phase 7 – Docs, Viva & Submission | 71–90 | Report, PPT, demo, final submission |

## 📝 License

This project is developed as part of an academic curriculum.

## 👤 Author

Abhin — *Interactive Vision-Based Educational Game System*
