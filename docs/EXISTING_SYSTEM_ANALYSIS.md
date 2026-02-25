# Existing System Analysis

**Project:** Interactive Vision-Based Educational Game System  
**Day 3 Deliverable**

---

## 1. Survey of Existing Vision-Based Educational Tools

### Comparison Table

| # | System | Technology | Target Age | Strengths | Limitations | Relevance |
|---|---|---|---|---|---|---|
| 1 | **LightUp (MIT Media Lab)** | Projection + CV, Arduino sensors | 6–12 | Research-backed, tangible learning with circuits | Requires custom hardware (Arduino, LEDs), complex setup, not for pre-K | High — projection-based interaction model |
| 2 | **Interactive Floor Projection (Lumo Play)** | Projector + depth camera (Kinect) | 3–8 | Full-body interaction, multiple games, commercial product | Expensive (~$3000+), requires ceiling-mount projector + Kinect, proprietary | High — floor projection + body tracking concept |
| 3 | **EyePlay / MotionMagix** | Projector + IR camera | 4–10 | Touchless gesture interaction, engaging animations | Very expensive (commercial), no customizable curriculum, black-box system | Medium — interactive projection reference |
| 4 | **Ball Tracking with OpenCV (PyImageSearch)** | Webcam + OpenCV HSV segmentation | N/A (demo) | Well-documented, open-source, real-time ball tracking | No educational game layer, no grid mapping, no homography, just tracking | High — core detection algorithm reference |
| 5 | **GCompris** | Desktop software (Qt/C++) | 2–10 | 150+ educational activities, open-source, multilingual | No physical interaction (mouse/touch only), no vision component | Low — game content & UX reference only |

### Detailed Analysis

#### 1. LightUp — MIT Media Lab
- **Tech:** Physical LEDs + Arduino + webcam + projection
- **How it works:** Children build circuits with LEDs; an overhead camera recognizes circuit configurations and projects augmented reality explanations
- **Gap:** Requires custom electronics hardware, too complex for ages 4–6, focused on STEM/circuits not general knowledge

#### 2. Lumo Play (Interactive Floor)
- **Tech:** Ceiling-mounted projector + Kinect depth camera + proprietary software
- **How it works:** Projects games onto floor; Kinect tracks body/feet positions; children step on projected elements
- **Gap:** Cost prohibitive ($3000–$5000), requires specific hardware (Kinect discontinued), not customizable for Indian curriculum, no ball-throwing mechanic

#### 3. EyePlay / MotionMagix
- **Tech:** Projector + infrared camera + cloud-based game library
- **How it works:** Commercial interactive projection system for play zones and schools
- **Gap:** Subscription-based, closed-source, cannot customize questions/categories, expensive

#### 4. PyImageSearch Ball Tracking Tutorial
- **Tech:** Standard webcam + OpenCV + Python
- **How it works:** HSV segmentation → contour detection → centroid tracking with trajectory trail
- **Gap:** No educational game (it's a tutorial), no impact detection, no grid mapping, no homography — purely a detection demo

#### 5. GCompris
- **Tech:** Qt/C++ desktop application
- **How it works:** Menu-based educational games (colors, shapes, math, reading) with mouse/touch interaction
- **Gap:** No physical/kinesthetic interaction, no computer vision, no projector-based play

---

## 2. Gap Analysis

| Existing Systems | Our System Fills The Gap |
|---|---|
| Expensive hardware (Kinect, custom sensors) | Uses a **standard webcam** (₹500–₹2000) + free software |
| Proprietary, closed-source | Fully **open-source** (Python + OpenCV) |
| Not customizable curriculum | **Teacher-editable question bank** (JSON format) |
| Not aligned to Indian curriculum | Mapped to **NCERT/CBSE** early-childhood outcomes |
| Complex setup (ceiling mount, IR sensors) | Simple setup — **webcam on tripod + any wall/screen** |
| Screen-based only (no physical interaction) | **Ball-throwing** — kinesthetic learning + motor skill development |
| Not targeted at ages 4–6 | Specifically designed for **kindergarten** pedagogy |

---

## 3. Problem Statement

> Current interactive educational systems for young children either rely on expensive proprietary hardware (depth cameras, IR sensors, commercial projection systems costing $3000+) or are limited to screen-based interactions that lack the kinesthetic engagement critical for ages 4–6. Existing open-source computer vision demos (such as ball tracking tutorials) demonstrate the technical feasibility of real-time object detection using standard webcams, but no system bridges this capability into a complete, curriculum-aligned educational game with grid-based answer selection, scoring, and child-friendly feedback.
>
> **This project proposes** an affordable, open-source, interactive educational game system using a standard webcam and OpenCV to detect a ball thrown at a projected answer grid. By combining computer vision (HSV segmentation, contour detection, homography mapping) with a configurable question engine aligned to NCERT/CBSE kindergarten learning outcomes, the system enables kinesthetic learning — where children physically interact with educational content — at a fraction of the cost of commercial alternatives. The target metrics are ≥90% ball detection accuracy, <200 ms latency, and sustained 30 FPS operation, making it viable for real classroom deployment.

---

## 4. References

1. LightUp — MIT Media Lab. https://www.media.mit.edu/projects/lightup/overview/
2. Lumo Play — Interactive Floor. https://www.lumoplay.com/
3. Rosebrock, A. (2015). *Ball Tracking with OpenCV*. PyImageSearch.
4. GCompris — Educational Software. https://gcompris.net/
5. MotionMagix — Interactive Projection. https://www.motionmagix.com/
