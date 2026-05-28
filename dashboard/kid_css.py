"""
Kid Dashboard CSS — All animations, styles, and visual effects.
"""

KID_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');

/* ═══════ GLOBAL ═══════ */
body {
    font-family: 'Nunito', 'Comic Neue', 'Segoe UI', sans-serif !important;
    background: linear-gradient(160deg, #FFF5F9 0%, #F0E6FF 40%, #E3F4FC 70%, #E3F8EC 100%) !important;
    min-height: 100vh;
}
* { box-sizing: border-box; }

/* ═══════ ANIMATIONS ═══════ */
@keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
}
@keyframes wiggle {
    0%, 100% { transform: rotate(0deg); }
    25% { transform: rotate(-5deg); }
    75% { transform: rotate(5deg); }
}
@keyframes sparkle {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.7; transform: scale(1.15); }
}
@keyframes slideUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes pulse-glow {
    0%, 100% { box-shadow: 0 4px 20px rgba(255,155,179,0.2); }
    50% { box-shadow: 0 4px 30px rgba(255,155,179,0.45); }
}
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-6px); }
}
@keyframes rainbow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes pop-in {
    0% { transform: scale(0.5); opacity: 0; }
    70% { transform: scale(1.1); }
    100% { transform: scale(1); opacity: 1; }
}
@keyframes confetti-fall {
    0% { transform: translateY(-10px) rotate(0deg); opacity: 1; }
    100% { transform: translateY(30px) rotate(360deg); opacity: 0; }
}

/* ═══════ HEADER ═══════ */
.kid-header {
    background: linear-gradient(135deg, #FFE8F0 0%, #F0E6FF 50%, #E3F4FC 100%);
    border-radius: 24px;
    padding: 20px 32px;
    margin-bottom: 20px;
    box-shadow: 0 4px 24px rgba(180,140,200,0.15);
    display: flex;
    align-items: center;
    justify-content: space-between;
    border: 2px solid rgba(196,168,255,0.3);
    animation: slideUp 0.6s ease-out;
}
.kid-header h1 {
    margin: 0;
    font-size: 2rem;
    font-weight: 900;
    background: linear-gradient(135deg, #FF9BB3, #C4A8FF, #7EC8E3);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: rainbow 4s ease infinite;
}
.mascot-emoji {
    font-size: 3rem;
    animation: bounce 2s ease-in-out infinite;
    cursor: pointer;
}
.mascot-emoji:hover { animation: wiggle 0.4s ease-in-out 3; }

/* ═══════ PROGRESS DASHBOARD ═══════ */
.progress-section {
    background: white;
    border-radius: 24px;
    padding: 20px 24px;
    margin-bottom: 20px;
    box-shadow: 0 4px 20px rgba(180,140,200,0.12);
    border: 2px solid rgba(126,200,227,0.25);
    animation: slideUp 0.7s ease-out;
}
.progress-bar-outer {
    background: #F0E6FF;
    border-radius: 20px;
    height: 28px;
    overflow: hidden;
    position: relative;
    border: 2px solid rgba(196,168,255,0.3);
}
.progress-bar-inner {
    height: 100%;
    border-radius: 20px;
    background: linear-gradient(90deg, #FF9BB3, #C4A8FF, #7EC8E3);
    background-size: 200% 100%;
    animation: rainbow 3s ease infinite;
    transition: width 1s ease-in-out;
    display: flex; align-items: center; justify-content: center;
    color: white; font-weight: 800; font-size: 0.85rem;
    text-shadow: 0 1px 2px rgba(0,0,0,0.15);
}
.star-display {
    font-size: 1.4rem;
    animation: sparkle 2s ease-in-out infinite;
    display: inline-block;
}
.level-badge {
    display: inline-block;
    padding: 6px 18px;
    border-radius: 20px;
    font-weight: 800;
    font-size: 1rem;
    color: white;
    text-shadow: 0 1px 3px rgba(0,0,0,0.15);
    animation: pulse-glow 2s ease-in-out infinite;
}

/* ═══════ ACTIVITY CARDS ═══════ */
.activity-card {
    border-radius: 24px;
    padding: 24px 20px;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    border: 3px solid rgba(255,255,255,0.6);
    box-shadow: 0 6px 24px rgba(180,140,200,0.15);
    animation: slideUp 0.5s ease-out backwards;
    position: relative;
    overflow: hidden;
}
.activity-card:hover {
    transform: translateY(-8px) scale(1.03);
    box-shadow: 0 12px 36px rgba(180,140,200,0.3);
    border-color: rgba(255,255,255,0.9);
}
.activity-card:active {
    transform: scale(0.97);
}
.activity-card .card-emoji {
    font-size: 3rem;
    display: block;
    margin-bottom: 8px;
    animation: float 3s ease-in-out infinite;
}
.activity-card .card-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: white;
    text-shadow: 0 2px 4px rgba(0,0,0,0.15);
    margin-bottom: 10px;
}
.activity-card .card-btn {
    background: rgba(255,255,255,0.35);
    border: 2px solid rgba(255,255,255,0.5);
    border-radius: 16px;
    padding: 8px 24px;
    color: white;
    font-weight: 700;
    font-size: 1rem;
    cursor: pointer;
    transition: all 0.2s;
    backdrop-filter: blur(4px);
}
.activity-card .card-btn:hover {
    background: rgba(255,255,255,0.55);
    transform: scale(1.05);
}

/* ═══════ METRIC CARDS ═══════ */
.kid-metric {
    background: white;
    border-radius: 20px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 4px 16px rgba(180,140,200,0.1);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    border: 2px solid transparent;
    animation: slideUp 0.5s ease-out backwards;
}
.kid-metric:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 28px rgba(180,140,200,0.2);
}
.kid-metric .metric-emoji { font-size: 1.8rem; margin-bottom: 4px; }
.kid-metric .metric-value {
    font-size: 1.6rem; font-weight: 900; color: #4A3B5C; margin: 2px 0;
}
.kid-metric .metric-label {
    font-size: 0.85rem; color: #A898BC; font-weight: 600;
}

/* ═══════ FEEDBACK AREA ═══════ */
.feedback-area {
    background: white;
    border-radius: 24px;
    padding: 20px 28px;
    margin-top: 20px;
    box-shadow: 0 4px 20px rgba(180,140,200,0.12);
    border: 2px solid rgba(126,216,166,0.25);
    text-align: center;
    min-height: 80px;
}
.feedback-correct {
    color: #4CD97B !important;
    animation: pop-in 0.5s ease-out;
}
.feedback-wrong {
    color: #FF8A8A !important;
    animation: wiggle 0.5s ease-in-out;
}

/* ═══════ CHART CARDS ═══════ */
.chart-card {
    background: white;
    border-radius: 24px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 4px 20px rgba(180,140,200,0.1);
    border: 2px solid rgba(196,168,255,0.15);
    animation: slideUp 0.6s ease-out backwards;
}
.chart-card h3 {
    color: #4A3B5C;
    font-weight: 800;
    font-size: 1.2rem;
    margin: 0 0 12px 0;
    padding-bottom: 8px;
    border-bottom: 3px solid rgba(196,168,255,0.2);
}

/* ═══════ LIVE PANEL ═══════ */
.live-panel {
    background: linear-gradient(135deg, #E3F4FC, #F0E6FF);
    border-radius: 24px;
    padding: 20px;
    border: 2px dashed rgba(126,200,227,0.4);
    text-align: center;
    min-height: 120px;
}
.live-panel .detected-object {
    font-size: 3rem;
    animation: pop-in 0.4s ease-out;
}
.live-panel .detection-label {
    font-size: 1.1rem;
    font-weight: 700;
    color: #4A3B5C;
    margin-top: 8px;
}

/* ═══════ SESSION CARDS ═══════ */
.session-card {
    background: white;
    border-radius: 16px;
    padding: 10px 14px;
    margin-bottom: 8px;
    box-shadow: 0 2px 10px rgba(180,140,200,0.08);
    border-left: 4px solid #C4A8FF;
    transition: transform 0.2s;
}
.session-card:hover { transform: translateX(4px); }

/* ═══════ DROPDOWN OVERRIDES ═══════ */
.Select-control { border-radius: 16px !important; }
.dash-dropdown .Select-control {
    background: white !important;
    border: 2px solid rgba(196,168,255,0.3) !important;
    border-radius: 16px !important;
}

/* ═══════ TAB OVERRIDES ═══════ */
.tab-container .tab {
    border-radius: 16px 16px 0 0 !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    padding: 10px 20px !important;
}

/* ═══════ RESPONSIVENESS ═══════ */
@media (max-width: 768px) {
    .kid-header h1 { font-size: 1.4rem; }
    .mascot-emoji { font-size: 2rem; }
    .activity-card .card-emoji { font-size: 2rem; }
    .activity-card .card-title { font-size: 1rem; }
}
"""
