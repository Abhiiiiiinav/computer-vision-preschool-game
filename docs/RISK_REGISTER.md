# 🚨 Risk Register

**Project:** Interactive Vision-Based Educational Game System Using OpenCV  
**Last Updated:** Day 1

---

## Risk Summary

| # | Risk | Category | Likelihood | Impact | Severity | Mitigation |
|---|---|---|---|---|---|---|
| R1 | Poor/variable lighting degrades ball detection accuracy | Technical | High | High | 🔴 Critical | Use CLAHE preprocessing; widen HSV ranges; document lighting requirements; test in 3+ conditions |
| R2 | Camera latency causes FPS drops below 30 | Technical | Medium | High | 🟠 High | Use threaded capture; reduce resolution; profile early (Day 25) |
| R3 | Ball bounce causes multiple trigger events | Technical | High | Medium | 🟠 High | Implement debounce timer (500ms); add state machine for detection flow |
| R4 | Homography mapping accuracy exceeds 2 cm error | Technical | Medium | High | 🟠 High | Use 6+ reference points instead of 4; validate with 20+ test positions |
| R5 | Ball color conflicts with background/surface colors | Technical | Medium | Medium | 🟡 Medium | Use a bright, distinct ball color; pre-test against projection surface |
| R6 | Webcam quality too low for reliable detection | Technical | Low | High | 🟡 Medium | Test early (Day 4); have backup camera identified; document minimum specs |
| R7 | Projector unavailable for testing | Resource | Medium | Medium | 🟡 Medium | Design system to work with any flat surface; test with monitor/wall first |
| R8 | Children disengage or misuse the system | Operational | Medium | Medium | 🟡 Medium | Design child-friendly UI; add encouraging feedback; keep sessions short (5–10 min) |
| R9 | Schedule slippage due to detection accuracy tuning | Schedule | High | Medium | 🟠 High | Allocate buffer days; start vision core early; accept 85%+ accuracy if 90% is unreachable |
| R10 | Memory leaks during long sessions | Technical | Medium | Medium | 🟡 Medium | Profile memory (Day 61); manage OpenCV frame buffers; test 2+ hour sessions |
| R11 | Library version incompatibilities | Technical | Low | Low | 🟢 Low | Pin versions in `requirements.txt`; use virtual environment |
| R12 | Guide feedback requires major design rework | Schedule | Low | High | 🟡 Medium | Share designs early and often; keep modular architecture to isolate changes |
| R13 | Multiple objects detected as ball | Technical | Medium | Medium | 🟡 Medium | Filter by contour area and roundness; use single-largest-contour strategy |
| R14 | Report writing takes longer than planned | Schedule | Medium | Low | 🟢 Low | Start documenting as you build (Day 27, 41, 55); don't leave all writing to Phase 7 |

---

## Risk Categories

- **Technical** — Related to software, hardware, or algorithm challenges
- **Schedule** — Related to timeline and deadline risks
- **Resource** — Related to hardware, tools, or human resources
- **Operational** — Related to real-world usage and classroom deployment

## Severity Scale

| Level | Description |
|---|---|
| 🔴 Critical | Could cause project failure; needs immediate mitigation |
| 🟠 High | Significant impact on quality or timeline; active monitoring required |
| 🟡 Medium | Manageable with planned mitigation; monitor weekly |
| 🟢 Low | Minimal impact; standard precautions sufficient |

---

## Review Schedule
- Update this register during every **Weekly Review** (Fridays)
- Add new risks as discovered during development
- Close resolved risks with resolution notes
