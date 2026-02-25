# System Design Document

**Project:** Interactive Vision-Based Educational Game System Using OpenCV  
**Version:** 1.0  
**Date:** _________  
**Author:** Abhin

---

## 1. Introduction

### 1.1 Purpose
This document describes the system architecture, module design, data flow, and interface specifications for the Interactive Vision-Based Educational Game System.

### 1.2 Scope
Covers all software modules from camera input to user feedback, including calibration, detection, mapping, game logic, and UI.

---

## 2. System Architecture

### 2.1 High-Level Architecture Diagram
_(Insert block diagram — to be created Day 8)_

```
[Camera] → [Preprocessing] → [Detection] → [Tracking] → [Impact Detection]
                                                              ↓
[Feedback Display] ← [Game Engine] ← [Grid Mapping] ← [Coordinate Transform]
```

### 2.2 Module Overview

| Module | Responsibility | Input | Output |
|---|---|---|---|
| CameraManager | Video capture & frame delivery | Camera ID, resolution | Raw frames (numpy array) |
| Preprocessor | Blur, color conversion, denoising | Raw frame | Cleaned HSV mask |
| BallDetector | Contour detection, centroid extraction | HSV mask | Centroid (x, y), radius |
| BallTracker | Temporal tracking, trajectory | Centroid stream | Smoothed position, velocity |
| ImpactDetector | Velocity analysis, debounce | Velocity stream | Impact event (x, y, timestamp) |
| CalibrationManager | Homography computation | Reference point pairs | Transformation matrix |
| CoordinateMapper | Pixel → projection mapping | Camera (x, y) | Projection (x, y) |
| GridManager | Grid partitioning, cell detection | Projection (x, y) | Cell index (row, col) |
| QuestionEngine | Question loading, randomization | Category, difficulty | Question + options |
| ScoreManager | Points, streaks, session history | Answer correctness | Score, stats |
| FeedbackRenderer | Visual + audio feedback | Answer result | Display update, sound |
| SessionController | Game lifecycle management | User commands | State transitions |

---

## 3. Module Design

### 3.1 Camera Module
_(Detail class design, methods, error handling — Day 15)_

### 3.2 Detection Module
_(Detail HSV segmentation, contour analysis — Days 17–19)_

### 3.3 Tracking Module
_(Detail temporal smoothing, occlusion handling — Day 20)_

### 3.4 Calibration Module
_(Detail homography workflow — Days 29–31)_

### 3.5 Grid Module
_(Detail grid partitioning logic — Days 34–36)_

### 3.6 Game Engine Module
_(Detail question engine, scoring — Days 43–46)_

### 3.7 UI/Feedback Module
_(Detail visual/audio feedback — Days 47–49)_

---

## 4. Data Design

### 4.1 Data Stores

| Store | Format | Purpose |
|---|---|---|
| Question Bank | JSON files | Store questions, options, correct answers |
| Calibration Data | .npz / .npy | Homography matrix and reference points |
| Session Log | CSV | Per-session scores and event history |
| Config | Python module | All tunable parameters |

### 4.2 Question JSON Schema
```json
{
    "category": "animals",
    "question_text": "Which animal says 'Moo'?",
    "question_image": "cow_question.png",
    "options": [
        {"text": "Cow", "image": "cow.png"},
        {"text": "Dog", "image": "dog.png"},
        {"text": "Cat", "image": "cat.png"}
    ],
    "correct_option": 0,
    "difficulty": "easy"
}
```

---

## 5. UML Diagrams

### 5.1 Use Case Diagram
_(To be created — Day 9)_

### 5.2 Context Flow Diagram (Level 0 DFD)
_(To be created — Day 10)_

### 5.3 Level 1 DFD
_(To be created — Day 10)_

### 5.4 Activity Diagram
_(To be created — Day 11)_

### 5.5 Class Diagram
_(To be created during implementation)_

---

## 6. Interface Design

### 6.1 Projection Layout
_(Wireframe of projected UI — question, options grid, score display)_

### 6.2 Teacher Configuration Interface
_(CLI/GUI for session setup)_

---

## 7. Algorithm Descriptions

### 7.1 HSV Color Segmentation
_(Pseudo-code and explanation — Day 17)_

### 7.2 Contour-Based Ball Detection
_(Pseudo-code and explanation — Day 19)_

### 7.3 Homography Transformation
_(Mathematical formulation — Day 30)_

### 7.4 Impact Detection via Velocity Analysis
_(Pseudo-code and explanation — Day 22)_

---

## 8. Traceability Matrix

| SRS Requirement | Design Module | Test Case |
|---|---|---|
| _(To be filled during Day 14 review)_ | | |

---

## 9. Revision History

| Version | Date | Changes | Author |
|---|---|---|---|
| 1.0 | _________ | Initial design document | Abhin |
