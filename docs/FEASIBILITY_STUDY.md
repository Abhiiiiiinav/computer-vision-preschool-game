# Feasibility Study

**Project:** Interactive Vision-Based Educational Game System Using OpenCV  
**Day 7 Deliverable**

---

## 1. Technical Feasibility ⚙️

### 1.1 Software Capabilities

| Component | Technology | Feasibility | Evidence |
|---|---|---|---|
| Ball detection | OpenCV HSV segmentation | ✅ Proven | PyImageSearch tutorial achieves real-time tracking at 30+ FPS |
| Contour analysis | OpenCV `findContours()` + `moments()` | ✅ Proven | Standard technique in 8/10 reviewed papers |
| Coordinate mapping | OpenCV `findHomography()` + `warpPerspective()` | ✅ Proven | Sub-pixel accuracy demonstrated in literature |
| Audio feedback | Pygame mixer | ✅ Proven | Widely used for game audio in Python |
| Data storage | JSON + CSV | ✅ Simple | No database needed for MVP |
| UI rendering | OpenCV drawing + Pygame display | ✅ Proven | Sufficient for projected grid + feedback |

### 1.2 Hardware Requirements

| Component | Minimum Spec | Availability | Cost |
|---|---|---|---|
| Webcam | 720p, 30 FPS, USB | ✅ Common | ₹500–₹2,000 |
| Computer | Dual-core CPU, 4 GB RAM, Python 3.10+ | ✅ Any modern PC | Already available |
| Projector | 800×600 resolution (optional) | ✅ Schools often have | Optional — can use monitor/wall |
| Ball | Solid color, 6–8 cm diameter, foam | ✅ Easily available | ₹50–₹200 |
| Projection surface | White wall / screen | ✅ Any classroom | ₹0 (existing wall) |

### 1.3 Technical Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Lighting variation | CLAHE preprocessing + configurable HSV ranges |
| Camera latency | Threaded capture, resolution reduction |
| Homography drift | Recalibration wizard, saved matrices |
| False positives | Contour area filtering, single-largest strategy |

**Verdict: ✅ TECHNICALLY FEASIBLE** — All core technologies are proven, well-documented, and achievable with standard hardware.

---

## 2. Economic Feasibility 💰

### 2.1 Development Cost

| Item | Cost | Notes |
|---|---|---|
| Python 3.10+ | ₹0 | Open-source |
| OpenCV | ₹0 | Open-source (BSD license) |
| NumPy | ₹0 | Open-source |
| Pygame | ₹0 | Open-source (LGPL) |
| pytest | ₹0 | Open-source |
| VS Code / IDE | ₹0 | Free |
| Git / GitHub | ₹0 | Free for public/student repos |
| draw.io (diagrams) | ₹0 | Free online tool |
| **Total Software** | **₹0** | Entirely open-source stack |

### 2.2 Hardware Cost

| Item | Cost (INR) | Notes |
|---|---|---|
| Webcam (if not built-in) | ₹500–₹2,000 | Logitech C270 or similar |
| Foam ball (set of 4 colors) | ₹100–₹300 | Available at toy stores |
| Tripod (optional) | ₹500–₹1,000 | For camera mounting |
| **Total Hardware** | **₹1,100–₹3,300** | One-time cost |

### 2.3 Running Cost
- Electricity for PC: negligible (standard use)
- No cloud/server costs
- No subscription fees
- No maintenance contracts

**Verdict: ✅ ECONOMICALLY FEASIBLE** — Total cost < ₹3,500 using entirely free, open-source software. Significantly cheaper than commercial alternatives ($3,000+ for Lumo Play, MotionMagix).

---

## 3. Operational Feasibility 🏢

### 3.1 Teacher Usability

| Aspect | Assessment |
|---|---|
| Session setup time | < 2 minutes (select category, difficulty, start) |
| Technical knowledge required | Minimal — CLI or simple menu interface |
| Calibration frequency | Once per room setup (saved to file) |
| Question customization | Edit JSON files — simple format with examples |
| Troubleshooting | Clear error messages + quick recalibration option |

### 3.2 Child Usability

| Aspect | Assessment |
|---|---|
| Interaction method | Ball throwing — natural, intuitive for ages 4–6 |
| Learning curve | Near zero — throw ball at the picture you want |
| Physical requirements | Gross motor skills (throwing) — appropriate for age |
| Engagement factors | Colorful visuals, sound effects, celebration animations |
| Safety | Foam ball, standing distance markers |

### 3.3 Classroom Constraints

| Constraint | How Addressed |
|---|---|
| Limited space | Works in 2m × 2m area minimum |
| Noise | Audio volume configurable, can be muted |
| Multiple students | Sequential turn-taking, session history per student |
| Existing curriculum | Categories mapped to NCERT/CBSE outcomes |
| Supervision | Teacher controls session start/stop/pause |

**Verdict: ✅ OPERATIONALLY FEASIBLE** — Intuitive for children, manageable for teachers, compatible with classroom constraints.

---

## 4. Schedule Feasibility 📅

### 4.1 Timeline Assessment

| Phase | Days | Complexity | Risk | Assessment |
|---|---|---|---|---|
| Phase 1 — Foundations | 1–7 | Low | Low | ✅ Standard docs and setup |
| Phase 2 — Design | 8–14 | Medium | Low | ✅ Well-defined UML deliverables |
| Phase 3 — Vision Core | 15–28 | High | Medium | ⚠️ Most technical phase — buffer needed |
| Phase 4 — Calibration | 29–42 | High | Medium | ⚠️ Homography accuracy may need tuning |
| Phase 5 — Game Logic | 43–56 | Medium | Low | ✅ Straightforward once vision works |
| Phase 6 — Testing | 57–70 | Medium | Low | ✅ Well-defined test protocol |
| Phase 7 — Docs & Viva | 71–90 | Medium | Low | ✅ 20 days for report + prep |

### 4.2 Buffer Analysis
- **Phase 3 & 4 (Vision + Calibration):** 28 days allocated — the most critical phases. If accuracy tuning extends, can borrow 3–5 days from Phase 6 testing (reduce stress tests)
- **Phase 7 (Documentation):** 20 days is generous — report writing can start earlier by documenting during development (Days 27, 41, 55)
- **Overall:** 90 days is achievable with disciplined daily work (7 hrs/day)

### 4.3 Evidence
- This 90-day plan itself serves as evidence of schedule feasibility
- Weekly review checkpoints ensure early detection of delays
- Modular architecture allows parallel work on independent modules

**Verdict: ✅ SCHEDULE FEASIBLE** — 90 days is sufficient with the structured plan. Phases 3–4 are the highest risk, but adequate buffer exists.

---

## 5. Overall Feasibility Assessment

| Dimension | Status | Confidence |
|---|---|---|
| Technical | ✅ Feasible | High — all technologies proven |
| Economic | ✅ Feasible | Very High — ₹0 software cost |
| Operational | ✅ Feasible | High — intuitive for users |
| Schedule | ✅ Feasible | Medium-High — depends on vision accuracy tuning |

### Final Verdict

> **The project is FEASIBLE across all dimensions.** The primary risk area is the vision core (Phases 3–4), where lighting conditions and homography accuracy may require iterative tuning. This risk is mitigated by allocating 28 days to these phases and maintaining configurable parameters. The open-source, low-cost approach makes this system uniquely accessible compared to commercial alternatives costing 100× more.

---

## 6. Approval

| Reviewer | Date | Status |
|---|---|---|
| Student (Self) | _________ | ☐ Approved |
| Project Guide | _________ | ☐ Approved |
