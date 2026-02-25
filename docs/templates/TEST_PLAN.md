# Test Plan

**Project:** Interactive Vision-Based Educational Game System Using OpenCV  
**Version:** 1.0  
**Date:** _________  
**Author:** Abhin

---

## 1. Introduction

### 1.1 Purpose
This document defines the test strategy, test cases, and acceptance criteria for the Interactive Vision-Based Educational Game System.

### 1.2 Scope
Covers unit testing, integration testing, performance testing, and user acceptance testing for all system modules.

### 1.3 Test Tools
- **Framework:** pytest
- **Coverage:** pytest-cov (target ≥ 80%)
- **Profiling:** cProfile, time.perf_counter()
- **Data Analysis:** pandas (for accuracy metrics)

---

## 2. Test Strategy

### 2.1 Unit Testing
- Test each module in isolation with mock inputs
- Focus on edge cases and boundary conditions
- Run automatically via `pytest`

### 2.2 Integration Testing
- Test module interactions (detection → mapping → game engine)
- Verify data flow integrity across boundaries
- Test configuration propagation

### 2.3 Performance Testing
- Measure FPS, latency, and memory usage under load
- Stress test with extreme lighting and rapid ball motion
- Long-duration stability testing (2+ hours)

### 2.4 User Acceptance Testing
- Classroom simulation with 3–5 child participants
- Teacher usability evaluation
- Qualitative feedback collection

---

## 3. Test Cases

### 3.1 Camera Module

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-01 | Camera initialization | Valid camera ID | VideoCapture opens successfully | ☐ |
| TC-02 | Camera init — invalid ID | Invalid camera ID | Graceful error with retry | ☐ |
| TC-03 | Frame capture at 30 FPS | Live camera feed | Average FPS ≥ 30 | ☐ |
| TC-04 | 30-min stability test | Continuous capture | No crashes or frame drops | ☐ |

### 3.2 Detection Module

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-05 | Red ball detection | Frame with red ball | Ball centroid detected | ☐ |
| TC-06 | Green ball detection | Frame with green ball | Ball centroid detected | ☐ |
| TC-07 | No ball in frame | Empty frame | No detection (no crash) | ☐ |
| TC-08 | Multiple objects | Frame with ball + noise | Only ball detected | ☐ |
| TC-09 | Noise filtering | Noisy frame | Clean mask output | ☐ |

### 3.3 Tracking Module

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-10 | Single ball tracking | Moving ball | Consistent trajectory | ☐ |
| TC-11 | Brief occlusion (< 5 frames) | Ball temporarily hidden | Position interpolated | ☐ |
| TC-12 | Long occlusion (> 5 frames) | Ball hidden > 5 frames | Tracking reset | ☐ |

### 3.4 Impact Detection Module

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-13 | Single impact | Ball hits surface | Single impact event | ☐ |
| TC-14 | Bounce rejection | Ball bounces after impact | Only 1 event (debounced) | ☐ |
| TC-15 | Rapid throws | 10 throws < 2s apart | Exactly 10 events | ☐ |

### 3.5 Calibration & Mapping

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-16 | 4-point calibration | 4 reference pairs | Valid homography matrix | ☐ |
| TC-17 | Mapping accuracy | 20 known positions | Mean error < 2 cm | ☐ |
| TC-18 | Grid cell detection | Impact at grid center | Correct cell ID | ☐ |
| TC-19 | Boundary hit | Impact at cell border | Nearest cell returned | ☐ |

### 3.6 Game Engine

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-20 | Question loading | Valid JSON file | Questions loaded correctly | ☐ |
| TC-21 | Question randomization | Same category, 2 runs | Different order | ☐ |
| TC-22 | Correct answer scoring | Correct cell selected | Points awarded | ☐ |
| TC-23 | Incorrect answer | Wrong cell selected | No points, feedback shown | ☐ |
| TC-24 | Streak bonus | 3 correct in a row | Streak bonus applied | ☐ |
| TC-25 | Session completion | 10 questions answered | Session ends, score shown | ☐ |

### 3.7 End-to-End

| TC ID | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| TC-26 | Full game loop | Complete session | All modules work together | ☐ |
| TC-27 | Camera disconnect | Unplug camera mid-game | Graceful pause + alert | ☐ |
| TC-28 | Recovery | Reconnect camera | Game resumes | ☐ |

---

## 4. Performance Benchmarks

| Metric | Target | Measured | Status |
|---|---|---|---|
| Ball detection accuracy | ≥ 90% | _________ | ☐ |
| Grid selection accuracy | ≥ 85% | _________ | ☐ |
| End-to-end latency | < 200 ms | _________ | ☐ |
| Sustained FPS | ≥ 30 FPS | _________ | ☐ |
| Memory stability (1 hr) | No leaks | _________ | ☐ |
| Code coverage | ≥ 80% | _________ | ☐ |

---

## 5. Acceptance Criteria

The system passes acceptance testing when:
1. All High-priority test cases pass
2. Ball detection accuracy ≥ 90%
3. Grid selection accuracy ≥ 85%
4. End-to-end latency < 200 ms
5. System runs stable for ≥ 2 hours
6. Positive qualitative feedback from classroom simulation

---

## 6. Risk & Contingency

| Risk | Impact | Contingency |
|---|---|---|
| Poor lighting → low accuracy | High | Widen HSV ranges, add CLAHE preprocessing |
| Camera lag → high latency | Medium | Enable threaded capture, reduce resolution |
| Ball bounces → multiple triggers | Medium | Increase debounce duration |
| Children throw too fast | Low | Add visual "ready" indicator between rounds |
