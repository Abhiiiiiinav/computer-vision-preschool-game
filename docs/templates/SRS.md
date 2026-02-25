# Software Requirements Specification (SRS)

**Project:** Interactive Vision-Based Educational Game System Using OpenCV  
**Version:** 1.0  
**Date:** _________  
**Author:** Abhin

---

## 1. Introduction

### 1.1 Purpose
This document specifies the software requirements for the Interactive Vision-Based Educational Game System — an OpenCV-powered ball-throwing game designed to teach kindergarten children (ages 4–6) about colors, animals, fruits, and vegetables through physical interaction with a projected grid.

### 1.2 Scope
The system uses a camera to detect a ball thrown at a projected answer grid, maps the impact position to a grid cell, evaluates the answer, and provides audio-visual feedback. It is intended for classroom use under teacher supervision.

### 1.3 Definitions & Acronyms

| Term | Definition |
|---|---|
| HSV | Hue, Saturation, Value — a color space model |
| Homography | A projective transformation mapping one plane to another |
| FPS | Frames Per Second |
| MVP | Minimum Viable Product |
| SRS | Software Requirements Specification |
| DFD | Data Flow Diagram |

### 1.4 References
- IEEE Std 830-1998 — Recommended Practice for SRS
- OpenCV 4.x Documentation
- NCERT Early Childhood Curriculum

---

## 2. Overall Description

### 2.1 Product Perspective
_(Describe how this system fits into the broader educational technology landscape)_

### 2.2 Product Functions (Summary)
1. Capture live video from a camera
2. Detect and track a colored ball in real-time
3. Detect ball impact on a projection surface
4. Map impact position to a grid cell (answer option)
5. Evaluate the selected answer against the correct answer
6. Provide visual and audio feedback
7. Track scores and session progress

### 2.3 User Classes
- **Child (Player):** Ages 4–6, interacts by throwing a ball
- **Teacher (Admin):** Configures the game, selects categories/difficulty, reviews scores
- **System:** Camera + game engine (automated processing)

### 2.4 Operating Environment
- PC with Python 3.10+, webcam, and optional projector
- Well-lit indoor room (classroom)
- Projection surface (white wall or screen)

### 2.5 Assumptions & Dependencies
- A1: Room has consistent, indirect lighting (no direct sunlight)
- A2: Only one ball is in the camera's field of view at a time
- A3: Ball is a solid, distinct color (e.g., red, green, blue)
- A4: Camera is mounted at a fixed position during gameplay
- A5: Children are supervised by a teacher during sessions

---

## 3. Functional Requirements

### 3.1 Camera Input Module

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The system shall capture video at ≥ 30 FPS at 720p resolution | High |
| FR-02 | The system shall handle camera disconnection gracefully with retry logic | High |
| FR-03 | The system shall support configurable camera resolution (720p / 1080p) | Medium |

### 3.2 Ball Detection Module

| ID | Requirement | Priority |
|---|---|---|
| FR-04 | The system shall detect a colored ball using HSV color segmentation | High |
| FR-05 | The system shall filter noise using morphological operations | High |
| FR-06 | The system shall extract ball centroid using contour analysis | High |
| FR-07 | The system shall support configurable ball color via HSV thresholds | Medium |

### 3.3 Ball Tracking Module

| ID | Requirement | Priority |
|---|---|---|
| FR-08 | The system shall track the ball across consecutive frames | High |
| FR-09 | The system shall handle brief occlusions (≤ 5 lost frames) | Medium |
| FR-10 | The system shall visualize ball trajectory on the display | Low |

### 3.4 Impact Detection Module

| ID | Requirement | Priority |
|---|---|---|
| FR-11 | The system shall detect ball impact via velocity drop analysis | High |
| FR-12 | The system shall debounce triggers (ignore within 500 ms of last) | High |
| FR-13 | The system shall log impact coordinates and timestamps | Medium |

### 3.5 Calibration & Mapping Module

| ID | Requirement | Priority |
|---|---|---|
| FR-14 | The system shall capture reference points for homography calibration | High |
| FR-15 | The system shall compute and store a homography transformation matrix | High |
| FR-16 | The system shall map camera pixel coordinates to projection plane coords | High |
| FR-17 | The system shall validate mapping accuracy (target: error < 2 cm) | High |

### 3.6 Grid Module

| ID | Requirement | Priority |
|---|---|---|
| FR-18 | The system shall overlay a configurable grid (default 3×3) on the projection | High |
| FR-19 | The system shall map impact coordinates to a grid cell index (row, col) | High |
| FR-20 | The system shall handle boundary hits using nearest-cell logic | Medium |

### 3.7 Game Engine Module

| ID | Requirement | Priority |
|---|---|---|
| FR-21 | The system shall load questions from a structured JSON question bank | High |
| FR-22 | The system shall randomize question order within a session | High |
| FR-23 | The system shall map answer options to grid cells | High |
| FR-24 | The system shall evaluate the selected cell against the correct answer | High |
| FR-25 | The system shall support multiple question types (image, text, color-match) | Medium |

### 3.8 Scoring Module

| ID | Requirement | Priority |
|---|---|---|
| FR-26 | The system shall award points for correct answers | High |
| FR-27 | The system shall track streak bonuses for consecutive correct answers | Medium |
| FR-28 | The system shall store session history for teacher review | Medium |

### 3.9 Feedback Module

| ID | Requirement | Priority |
|---|---|---|
| FR-29 | The system shall display green/red highlights for correct/incorrect answers | High |
| FR-30 | The system shall play audio feedback (chime for correct, tone for incorrect) | High |
| FR-31 | The system shall display the running score during gameplay | Medium |

### 3.10 Session Control

| ID | Requirement | Priority |
|---|---|---|
| FR-32 | The system shall support session lifecycle: Start → Play → Pause → Resume → End | High |
| FR-33 | The system shall allow configurable round limits (default: 10 questions) | Medium |

---

## 4. Non-Functional Requirements

| ID | Requirement | Category | Target |
|---|---|---|---|
| NFR-01 | End-to-end latency from ball impact to feedback display | Performance | < 200 ms |
| NFR-02 | Sustained frame rate under full pipeline load | Performance | ≥ 30 FPS |
| NFR-03 | Ball detection accuracy | Accuracy | ≥ 90% |
| NFR-04 | Grid cell selection accuracy | Accuracy | ≥ 85% |
| NFR-05 | System uptime for continuous sessions | Reliability | ≥ 2 hours without crash |
| NFR-06 | Memory usage during 1-hour session | Reliability | Stable (no leaks) |
| NFR-07 | UI readability from 2–3 meters distance | Usability | Large fonts, high contrast |
| NFR-08 | Child engagement feedback (qualitative) | Usability | Positive |
| NFR-09 | Time for teacher to configure a session | Usability | < 2 minutes |
| NFR-10 | Portability across Windows/Linux | Portability | Python + OpenCV compatible |
| NFR-11 | Test code coverage | Maintainability | ≥ 80% |

---

## 5. System Boundaries

### 5.1 In Scope
- Real-time ball detection and tracking
- Camera-to-projection coordinate mapping
- Grid-based answer selection
- Audio-visual feedback
- Score tracking and session management
- 4 learning categories (Colors, Animals, Fruits, Vegetables)

### 5.2 Out of Scope
- Multi-player simultaneous detection
- Online/network features
- Mobile app version
- Speech recognition / NLP interaction
- AI-adaptive question difficulty

---

## 6. Appendices

### A. Requirement Traceability Matrix
_(To be completed during Design phase — Day 14)_

| Requirement | Design Module | Test Case |
|---|---|---|
| FR-01 | CameraManager | TC-01 |
| FR-04 | BallDetector | TC-04 |
| ... | ... | ... |
