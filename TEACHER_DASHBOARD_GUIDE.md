# Teacher Dashboard Guide

## How to View Student Progress Reports

### Step 1: Generate Reports
1. Open the Smart Learning System
2. Click on the student's profile
3. Click the **"Dashboard"** button at the bottom
4. Wait a few seconds while reports are generated
5. A folder will automatically open with the student's reports

### Step 2: Understanding the Reports

Each student has their own folder in `data/reports/[StudentName]/` with 5 comprehensive reports:

#### 🎓 **teacher_dashboard.png** (NEW!)
**What it shows:** Comprehensive 4-tier analytics for classroom management

**Tier 1: Class Overview (Top-Left)**
- Average accuracy per module (bar chart with color coding)
- Weekly accuracy trend (line chart with arrows)
- Sessions completed count with trend indicator
- Students at risk list

**Tier 2: Module Performance (Top-Right)**
- Accuracy heatmap showing performance across modules
- Average time to answer per module
- Difficulty distribution (easy/medium/hard)

**Tier 3: Module-Specific Signals (Bottom-Left)**
- Emotion Confusion Matrix (Empathy Training) - which emotions students confuse
- Clue Dependency Score (Who's That) - how many clues students need
- Wrong Bin Patterns (Grab & Sort) - common categorization errors

**Tier 4: Per-Student Breakdown (Bottom-Right)**
- Table with name, accuracy, streak, weakest module, last active
- 7-day sparklines showing recent performance trends
- Anomaly flags (⚠) for sudden performance drops

**What to do:**
- Red highlighting = student needs immediate attention
- Green = student is doing well
- Yellow = moderate performance, monitor closely
- Use emotion confusion matrix to target specific empathy training
- Use wrong bin patterns to address conceptual misunderstandings

---

#### 🌟 **student_dashboard.png** (NEW!)
**What it shows:** Child-friendly progress visualization for student motivation

**Top Section: Progress & Rewards**
- XP bar showing current level and progress to next level
- Badges earned (7-Day Streak 🔥, Accuracy Master 🎯, Speed Demon ⚡)
- Questions answered (correct/total, today)
- Best streak (all-time and today)

**Bottom Section: Per-Module Stats**
- Star ratings (1-3 stars) for each module based on accuracy
- Sessions played count
- Last played date
- Recommended next module with encouraging message

**What to do:**
- Share this dashboard with students to celebrate their progress
- Use it during one-on-one check-ins to set goals
- Encourage students to earn more badges and level up
- Follow the recommended next module suggestion

---

#### 📊 **[StudentName]_Progress.png**
**What it shows:** How the student is improving in each learning activity

- **Top Row:** 5 small charts showing scores over time for each game
  - Line going up = student is improving ✓
  - Line going down = student needs help
  - Green arrow (↑) = getting better
  - Red arrow (↓) = struggling

- **Middle Bar Chart:** Speed of learning
  - Green bars = improving quickly
  - Red bars = needs more practice
  - Taller bars = faster progress

- **Bottom Radar Chart:** Current skill levels
  - Bigger shape = better overall skills
  - Gray dotted line = target level (80%)

**What to do:**
- If you see red arrows or bars, spend more time on that activity
- Celebrate green arrows with the student!

---

#### 🏆 **[StudentName]_Achievements.png**
**What it shows:** Badges and milestones the student has earned

- **Colored circles with ✓** = Badge earned! (shows date)
- **Gray circles with ?** = Not earned yet

**Badge Categories:**
- **Gross Motor** (Green) - Physical movement skills
- **Cognitive** (Brown) - Thinking and problem-solving
- **Language** (Teal) - Communication skills
- **Fine Motor** (Purple) - Hand coordination
- **Social-Emotional** (Orange) - Understanding feelings

**What to do:**
- Celebrate earned badges with the student
- Use gray badges as goals to work toward

---

#### 📈 **[StudentName]_Challenge_Levels.png**
**What it shows:** How the game difficulty adjusts for the student

- **Blue line** = difficulty level over time
- **Green dots** = level increased (student doing well!)
- **Red dots** = level decreased (student needed easier questions)

**Zones:**
- **Green zone (1-4)** = Easy level
- **Orange zone (4-7)** = Medium level
- **Red zone (7-10)** = Hard level

**What to do:**
- If the line stays in green zone, student may need more challenge
- If the line bounces up and down, that's normal - the system is adapting!
- If the line stays in red zone, student may be frustrated - consider easier activities

---

### Step 3: Sharing Reports

**For Parent Meetings:**
1. Navigate to `data/reports/[StudentName]/`
2. The folder and files are named with the student's name for easy identification
3. Open the images in any photo viewer
4. You can print them or email them to parents

**For School Records:**
- Reports are automatically saved each time you click "Dashboard"
- Old reports are replaced with new ones
- To keep history, copy the folder and rename it with a date (e.g., "Rohan_March2026")

---

### Understanding Module-Specific Signals

#### Emotion Confusion Matrix (Empathy Training)
Shows which emotions students commonly confuse with each other.

**Example:**
- "Worried → Scared: 5×" means the student confused "worried" for "scared" 5 times
- Darker red = more confusions
- No confusions = "All correct!" message

**What to do:**
- Focus on emotions that are frequently confused
- Use real-life examples to teach the difference
- Practice with facial expression games

#### Clue Dependency Score (Who's That)
Shows how many clues students need to solve riddles.

**Zones:**
- **Low (0-1 clues)** = Student is great at deductive reasoning
- **Medium (1-2 clues)** = Normal performance
- **High (2-3 clues)** = Student needs help with logical thinking

**What to do:**
- If in high zone, practice with simpler riddles first
- Encourage students to think before asking for clues
- Celebrate when students solve with fewer clues

#### Wrong Bin Patterns (Grab & Sort)
Shows common categorization errors.

**Example:**
- "apple→vehicles: 3×" means student put apple in vehicles bin 3 times
- Darker red = more frequent error

**What to do:**
- Address conceptual misunderstandings (e.g., what is a fruit vs vehicle)
- Use real objects to reinforce categories
- Practice sorting with physical items before digital game

---

### Troubleshooting

**Q: The folder doesn't open automatically**
- Manually navigate to: `data/reports/` and find the student's folder

**Q: I see an error message**
- Make sure the student has played at least one game session
- Check that matplotlib is installed: `pip install matplotlib`

**Q: Reports look empty**
- Student needs to complete more game sessions to generate meaningful data
- At least 2-3 sessions are needed for progress trends

**Q: I want to compare multiple students**
- Each student has their own folder named after them
- Open multiple folders side-by-side to compare
- Example: Open "Rohan" and "Priya" folders together

---

### Tips for Non-Technical Teachers

✓ **You don't need to understand the technical details** - just look at the colors and arrows!

✓ **Green = Good, Red = Needs Help** - it's that simple

✓ **Focus on trends, not single numbers** - is the student improving over time?

✓ **Use reports for conversations** - show students their progress and set goals together

✓ **Generate reports weekly** - this gives enough time to see meaningful changes

---

### Quick Reference

| Report | What to Look For | Action |
|--------|------------------|--------|
| Progress | Green arrows ↑ | Celebrate! |
| Progress | Red arrows ↓ | More practice needed |
| Achievements | Colored badges | Earned! |
| Achievements | Gray badges | Goals to work toward |
| Challenge Levels | Line going up | Student improving |
| Challenge Levels | Line bouncing | Normal adaptation |

---

**Need Help?** Contact your technical support or refer to the main README.md file.
