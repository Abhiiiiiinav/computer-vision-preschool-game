"""
Student Dashboard — Generate Child-Friendly Dashboard for Students
===================================================================
Generates engaging student dashboard with progress, rewards, XP, badges,
and per-module statistics.

Designed for early childhood education with bright colors and encouraging language.
"""

import os
import sys
from typing import Dict, List, Any, Optional, TypedDict, Tuple
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for PNG generation
import matplotlib.pyplot as plt
from matplotlib.axes import Axes

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.session_analytics import SessionAnalytics
from analytics.analytics_engine import AnalyticsEngine


# ═══════════════════════════════════════════════════════════════
# DATA MODELS
# ═══════════════════════════════════════════════════════════════

class StudentDashboardData(TypedDict):
    """Complete data structure for student dashboard rendering."""
    progress_rewards: Dict[str, Any]
    per_module_stats: Dict[str, Any]


# ═══════════════════════════════════════════════════════════════
# STUDENT DASHBOARD
# ═══════════════════════════════════════════════════════════════

class StudentDashboard:
    """Generate child-friendly student dashboard as PNG image."""
    
    def __init__(self, analytics: SessionAnalytics, engine: AnalyticsEngine):
        """Initialize with analytics and engine instances.
        
        Args:
            analytics: SessionAnalytics instance for data access
            engine: AnalyticsEngine instance for predictive signals
        """
        self.analytics = analytics
        self.engine = engine
    
    def generate(self, child_id: str, save_path: Optional[str] = None) -> str:
        """Generate complete student dashboard PNG.
        
        Args:
            child_id: Unique identifier for the child
            save_path: Optional custom save path. If None, uses default:
                      data/reports/{student_name}/student_dashboard.png
        
        Returns:
            File path to generated PNG
            
        Preconditions:
            - child_id exists in session data
            - At least one session has been logged for the child
            
        Postconditions:
            - PNG file is created at save_path
            - File is saved to data/reports/{student_name}/student_dashboard.png
            - Figure is closed to free memory
        """
        import os
        import re
        import datetime
        from core.profile_manager import ProfileManager
        
        try:
            # Step 1: Get student name for folder path
            profile_manager = ProfileManager()
            student = profile_manager.get_student(child_id)
            
            if student:
                student_name = student.get("name", "Unknown")
            else:
                # Fallback: use child_id as name
                student_name = child_id[:8]
            
            # Sanitize student name for file path
            student_name_safe = re.sub(r'[^\w\s-]', '', student_name).strip().replace(' ', '_')
            
            # Step 2: Determine save path
            if save_path is None:
                reports_dir = os.path.join("data", "reports", student_name_safe)
                os.makedirs(reports_dir, exist_ok=True)
                save_path = os.path.join(reports_dir, "student_dashboard.png")
            
            # Step 3: Prepare data for progress & rewards
            
            # Calculate XP and level
            xp, level = self.calculate_xp_and_level(child_id)
            next_level_at = level * 300
            
            # Calculate XP earned this week
            sessions = self.analytics.logger.get_sessions(child_id=child_id)
            now = datetime.datetime.now()
            xp_this_week = 0
            
            for session in sessions:
                date_str = session.get("date")
                if date_str:
                    try:
                        session_date = datetime.datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        days_ago = (now - session_date).days
                        
                        if days_ago <= 7:
                            score = session.get("score", 0)
                            xp_this_week += score * 10
                    except (ValueError, AttributeError):
                        continue
            
            # Get badges earned
            badges = self.get_badges_earned(child_id)
            
            # Calculate questions answered
            total_correct = 0
            total_questions = 0
            today_questions = 0
            
            for session in sessions:
                score = session.get("score", 0)
                questions_asked = session.get("questions_asked", 0)
                
                total_correct += score
                total_questions += questions_asked
                
                # Check if session is from today
                date_str = session.get("date")
                if date_str:
                    try:
                        session_date = datetime.datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        if session_date.date() == now.date():
                            today_questions += questions_asked
                    except (ValueError, AttributeError):
                        continue
            
            # Calculate streak (simplified: count consecutive days with sessions)
            session_dates = set()
            for session in sessions:
                date_str = session.get("date")
                if date_str:
                    try:
                        session_date = datetime.datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        session_dates.add(session_date.date())
                    except (ValueError, AttributeError):
                        continue
            
            # Calculate current streak
            current_streak = 0
            check_date = now.date()
            
            while check_date in session_dates:
                current_streak += 1
                check_date -= datetime.timedelta(days=1)
            
            # Calculate all-time best streak
            if session_dates:
                sorted_dates = sorted(session_dates)
                max_streak = 1
                current_streak_calc = 1
                
                for i in range(1, len(sorted_dates)):
                    if (sorted_dates[i] - sorted_dates[i-1]).days == 1:
                        current_streak_calc += 1
                        max_streak = max(max_streak, current_streak_calc)
                    else:
                        current_streak_calc = 1
                
                all_time_streak = max_streak
            else:
                all_time_streak = 0
            
            progress_rewards_data = {
                "xp": {
                    "current": xp,
                    "level": level,
                    "next_level_at": next_level_at,
                    "earned_this_week": xp_this_week
                },
                "badges": badges,
                "questions_answered": {
                    "correct": total_correct,
                    "total": total_questions,
                    "today": today_questions
                },
                "best_streak": {
                    "all_time": all_time_streak,
                    "today": current_streak
                }
            }
            
            # Step 4: Prepare data for per-module stats
            
            # Get accuracy metrics
            accuracy_metrics = self.analytics.get_accuracy_metrics(child_id)
            per_module_accuracy = accuracy_metrics.get("per_module_accuracy", {})
            
            # Build modules data
            modules_stats = {}
            
            for module_name, accuracy in per_module_accuracy.items():
                # Calculate star rating (accuracy is percentage 0.0 to 100.0)
                if accuracy >= 85.0:
                    star_rating = 3
                elif accuracy >= 70.0:
                    star_rating = 2
                else:
                    star_rating = 1
                
                # Count sessions for this module
                sessions_played = sum(1 for s in sessions if s.get("module_name") == module_name)
                
                # Find last played date
                last_played = "Never"
                for session in sessions:
                    if session.get("module_name") == module_name:
                        last_played = session.get("date", "Never")
                        break
                
                modules_stats[module_name] = {
                    "star_rating": star_rating,
                    "sessions_played": sessions_played,
                    "last_played": last_played,
                    "accuracy": accuracy
                }
            
            # Get recommendation
            recommended_module, recommended_reason = self.recommend_next_module(child_id)
            
            per_module_stats_data = {
                "modules": modules_stats,
                "recommended_next": {
                    "module": recommended_module,
                    "reason": recommended_reason
                }
            }
            
            # Step 5: Create 2-panel figure layout
            fig = plt.figure(figsize=(14, 10))
            
            # Set child-friendly background color
            fig.patch.set_facecolor('#F0F8FF')  # Light blue background
            
            # Create 2 subplots (top and bottom)
            ax1 = plt.subplot(2, 1, 1)  # Top: Progress & Rewards
            ax2 = plt.subplot(2, 1, 2)  # Bottom: Per-Module Stats
            
            # Add main title with fun styling
            fig.suptitle(f"🌟 {student_name}'s Progress 🌟",
                        fontsize=22, fontweight='bold', y=0.98,
                        color='#2196F3')
            
            # Step 6: Call render methods
            self.render_progress_rewards(ax1, progress_rewards_data)
            self.render_per_module_mini_stats(ax2, per_module_stats_data)
            
            # Adjust layout
            plt.tight_layout(rect=[0, 0, 1, 0.97])
            
            # Step 7: Save figure as PNG
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            
            # Step 8: Close figure to free memory
            plt.close(fig)
            
            # Validate file was created
            if not os.path.exists(save_path):
                raise FileNotFoundError(f"Failed to create dashboard at {save_path}")
            
            return save_path
            
        except Exception as e:
            # Log error and re-raise
            print(f"Error generating student dashboard for child_id '{child_id}': {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def calculate_xp_and_level(self, child_id: str) -> Tuple[int, int]:
        """Calculate XP earned and current level.
        
        XP Calculation:
        - 10 XP per correct answer
        
        Level Calculation:
        - Level = floor(XP / 300) + 1
        - Level starts at 1
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            Tuple of (xp, level)
            
        Postconditions:
            - XP is non-negative
            - Level is at least 1
        """
        # Load all sessions for this child
        sessions = self.analytics.logger.get_sessions(child_id=child_id)
        
        # Calculate total XP from all sessions
        total_xp = 0
        
        for session in sessions:
            # Get score (number of correct answers)
            score = session.get("score", 0)
            
            # Award 10 XP per correct answer
            total_xp += score * 10
        
        # Ensure XP is non-negative
        total_xp = max(0, total_xp)
        
        # Calculate level: floor(XP / 300) + 1
        level = (total_xp // 300) + 1
        
        # Ensure level is at least 1
        level = max(1, level)
        
        return (total_xp, level)
    
    def get_badges_earned(self, child_id: str) -> List[Dict[str, Any]]:
        """Get list of badges earned (streak, accuracy, speed).
        
        Badge Types:
        - 7-Day Streak: 🔥 (sessions on 7 consecutive days)
        - Accuracy Master: 🎯 (accuracy >90% in 10 sessions)
        - Speed Demon: ⚡ (avg time <3s per question in 10 sessions)
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            List of badge dictionaries with name, icon, earned_date
            
        Postconditions:
            - No duplicate badges in list
            - All badges have name, icon, and earned_date fields
        """
        import datetime
        
        badges = []
        
        # Load all sessions for this child
        sessions = self.analytics.logger.get_sessions(child_id=child_id)
        
        if not sessions:
            return badges
        
        # ═══════════════════════════════════════════════════════════════
        # Badge 1: 7-Day Streak (sessions on 7 consecutive days)
        # ═══════════════════════════════════════════════════════════════
        
        # Extract dates from sessions
        session_dates = set()
        for session in sessions:
            date_str = session.get("date")
            if date_str:
                try:
                    # Parse date and extract just the date part (YYYY-MM-DD)
                    session_date = datetime.datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    session_dates.add(session_date.date())
                except (ValueError, AttributeError):
                    continue
        
        # Check for 7 consecutive days
        if len(session_dates) >= 7:
            sorted_dates = sorted(session_dates)
            
            # Check for consecutive streak
            max_streak = 1
            current_streak = 1
            
            for i in range(1, len(sorted_dates)):
                if (sorted_dates[i] - sorted_dates[i-1]).days == 1:
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 1
            
            if max_streak >= 7:
                # Find the date when 7-day streak was achieved
                earned_date = sorted_dates[6].isoformat()  # 7th day (0-indexed)
                badges.append({
                    "name": "7-Day Streak",
                    "icon": "🔥",
                    "earned_date": earned_date
                })
        
        # ═══════════════════════════════════════════════════════════════
        # Badge 2: Accuracy Master (accuracy >90% in 10 sessions)
        # ═══════════════════════════════════════════════════════════════
        
        # Get last 10 sessions with valid accuracy
        accuracy_sessions = []
        for session in sessions:
            accuracy_pct = self.analytics._extract_accuracy_pct(session)
            
            if accuracy_pct is not None:
                accuracy = accuracy_pct / 100.0
                # Validate bounds
                if 0.0 <= accuracy <= 1.0:
                    accuracy_sessions.append((session.get("date"), accuracy))
            
            if len(accuracy_sessions) >= 10:
                break
        
        if len(accuracy_sessions) >= 10:
            # Check if average accuracy >90%
            avg_accuracy = sum(acc for _, acc in accuracy_sessions[:10]) / 10
            
            if avg_accuracy > 0.90:
                # Use date of 10th session
                earned_date = accuracy_sessions[9][0] if accuracy_sessions[9][0] else datetime.datetime.now().isoformat()
                badges.append({
                    "name": "Accuracy Master",
                    "icon": "🎯",
                    "earned_date": earned_date
                })
        
        # ═══════════════════════════════════════════════════════════════
        # Badge 3: Speed Demon (avg time <3s per question in 10 sessions)
        # ═══════════════════════════════════════════════════════════════
        
        # Get last 10 sessions with valid time data
        speed_sessions = []
        for session in sessions:
            # Get duration and questions_asked
            duration = session.get("duration_seconds")
            questions_asked = session.get("questions_asked")
            
            if duration is None and "metrics" in session:
                duration = session["metrics"].get("duration_seconds")
            
            if questions_asked is None and "metrics" in session:
                questions_asked = session["metrics"].get("questions_asked")
            
            if duration is not None and questions_asked is not None and questions_asked > 0:
                avg_time_per_question = duration / questions_asked
                speed_sessions.append((session.get("date"), avg_time_per_question))
            
            if len(speed_sessions) >= 10:
                break
        
        if len(speed_sessions) >= 10:
            # Check if average time <3s per question
            avg_time = sum(time for _, time in speed_sessions[:10]) / 10
            
            if avg_time < 3.0:
                # Use date of 10th session
                earned_date = speed_sessions[9][0] if speed_sessions[9][0] else datetime.datetime.now().isoformat()
                badges.append({
                    "name": "Speed Demon",
                    "icon": "⚡",
                    "earned_date": earned_date
                })
        
        return badges
    
    def recommend_next_module(self, child_id: str) -> Tuple[str, str]:
        """AI-suggested next module with reason.
        
        Recommendation Logic:
        - Prioritize weakest module (lowest accuracy)
        - If all similar, recommend least recently played
        - Generate child-friendly reason with emoji
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            Tuple of (module_name, reason)
            
        Postconditions:
            - module_name is one of the 7 valid modules
            - reason is child-friendly string with emoji
        """
        # Get accuracy metrics
        accuracy_metrics = self.analytics.get_accuracy_metrics(child_id)
        per_module_accuracy = accuracy_metrics.get("per_module_accuracy", {})
        
        # Get all sessions to find last played dates
        sessions = self.analytics.logger.get_sessions(child_id=child_id)
        
        # Build last played map
        last_played = {}
        for session in sessions:
            module_name = session.get("module_name")
            if module_name and module_name not in last_played:
                last_played[module_name] = session.get("date", "")
        
        # Define all 7 valid modules
        all_modules = [
            "ball_tracking",
            "grab_sort",
            "reading",
            "empathy_training",
            "whos_that",
            "pose_matching",
            "memory_game"
        ]
        
        # Find weakest module (lowest accuracy)
        weakest_module = None
        min_accuracy = 100.0
        
        for module in all_modules:
            if module in per_module_accuracy:
                accuracy = per_module_accuracy[module]
                if accuracy < min_accuracy:
                    min_accuracy = accuracy
                    weakest_module = module
        
        # If we found a weak module (accuracy <75%), recommend it
        if weakest_module and min_accuracy < 75.0:
            reasons = {
                "ball_tracking": "Let's practice tracking! You'll get better 🎯",
                "grab_sort": "Sorting is fun! Let's try again 🎨",
                "reading": "Reading time! You're doing great 📚",
                "empathy_training": "Let's learn about feelings together 💖",
                "whos_that": "Riddle time! Can you guess? 🤔",
                "pose_matching": "Let's move and match poses! 🤸",
                "memory_game": "Memory challenge! You can do it 🧠"
            }
            return (weakest_module, reasons.get(weakest_module, "Let's try this one! 🌟"))
        
        # Otherwise, recommend least recently played module
        unplayed_modules = [m for m in all_modules if m not in last_played]
        
        if unplayed_modules:
            # Recommend first unplayed module
            recommended = unplayed_modules[0]
            return (recommended, "Try something new! You'll love it 🌟")
        
        # All modules played, find least recently played
        if last_played:
            # Sort by date (oldest first)
            sorted_modules = sorted(last_played.items(), key=lambda x: x[1])
            recommended = sorted_modules[0][0]
            
            reasons = {
                "ball_tracking": "Time to track some balls again! 🎯",
                "grab_sort": "Let's sort some more! 🎨",
                "reading": "More reading adventures await! 📚",
                "empathy_training": "Let's explore more feelings! 💖",
                "whos_that": "More riddles to solve! 🤔",
                "pose_matching": "Let's match more poses! 🤸",
                "memory_game": "Memory challenge time! 🧠"
            }
            return (recommended, reasons.get(recommended, "Let's play this again! 🌟"))
        
        # Fallback: recommend ball_tracking
        return ("ball_tracking", "Let's start with ball tracking! 🎯")
    
    def render_progress_rewards(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render progress & rewards section.
        
        Displays:
        - XP bar with current level and progress to next level
        - Badges earned with icons and dates
        - Questions answered (correct/total, today)
        - Best streak (all_time, today) with fire emoji
        
        Uses bright colors and large fonts for child engagement.
        
        Args:
            ax: Matplotlib axes object to render on
            data: progress_rewards data dictionary
        """
        from matplotlib.patches import Rectangle, FancyBboxPatch
        
        # Clear the axes
        ax.clear()
        ax.axis('off')
        
        # Extract data
        xp_data = data.get("xp", {})
        badges = data.get("badges", [])
        questions_answered = data.get("questions_answered", {})
        best_streak = data.get("best_streak", {})
        
        # ═══════════════════════════════════════════════════════════════
        # TOP: XP and Level Display
        # ═══════════════════════════════════════════════════════════════
        
        current_xp = xp_data.get("current", 0)
        level = xp_data.get("level", 1)
        next_level_at = xp_data.get("next_level_at", 300)
        earned_this_week = xp_data.get("earned_this_week", 0)
        
        # Calculate progress to next level
        xp_in_current_level = current_xp % 300
        progress_pct = xp_in_current_level / 300
        
        # Display level badge (large, colorful)
        level_x, level_y = 0.15, 0.80
        
        # Draw level badge background (star shape approximation with circle)
        circle = plt.Circle((level_x, level_y), 0.08, color='#FFD700', 
                           transform=ax.transAxes, zorder=2)
        ax.add_patch(circle)
        
        # Level number
        ax.text(level_x, level_y, f"Lv {level}",
               ha='center', va='center', fontsize=20, fontweight='bold',
               color='white', transform=ax.transAxes, zorder=3)
        
        # XP progress bar
        bar_x, bar_y = 0.25, 0.78
        bar_width, bar_height = 0.50, 0.05
        
        # Background bar (gray)
        bg_rect = FancyBboxPatch((bar_x, bar_y), bar_width, bar_height,
                                boxstyle="round,pad=0.01", 
                                facecolor='#E0E0E0', edgecolor='black', linewidth=2,
                                transform=ax.transAxes)
        ax.add_patch(bg_rect)
        
        # Progress bar (gradient blue to purple)
        if progress_pct > 0:
            progress_rect = FancyBboxPatch((bar_x, bar_y), bar_width * progress_pct, bar_height,
                                          boxstyle="round,pad=0.01",
                                          facecolor='#2196F3', edgecolor='none',
                                          transform=ax.transAxes)
            ax.add_patch(progress_rect)
        
        # XP text on bar
        ax.text(bar_x + bar_width/2, bar_y + bar_height/2,
               f"{xp_in_current_level} / {300} XP",
               ha='center', va='center', fontsize=12, fontweight='bold',
               color='black', transform=ax.transAxes)
        
        # Total XP and earned this week
        ax.text(bar_x + bar_width + 0.02, bar_y + bar_height/2,
               f"Total: {current_xp} XP",
               ha='left', va='center', fontsize=10,
               transform=ax.transAxes)
        
        if earned_this_week > 0:
            ax.text(bar_x + bar_width/2, bar_y - 0.03,
                   f"+{earned_this_week} XP this week! 🎉",
                   ha='center', va='top', fontsize=9, color='#4CAF50',
                   transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # MIDDLE: Badges Earned
        # ═══════════════════════════════════════════════════════════════
        
        badges_y = 0.55
        
        ax.text(0.5, badges_y + 0.10, "Badges Earned",
               ha='center', va='center', fontsize=16, fontweight='bold',
               transform=ax.transAxes)
        
        if badges:
            # Display badges in a row
            badge_spacing = 0.25
            start_x = 0.5 - (len(badges) - 1) * badge_spacing / 2
            
            for i, badge in enumerate(badges):
                badge_x = start_x + i * badge_spacing
                
                # Draw badge background (circle)
                circle = plt.Circle((badge_x, badges_y), 0.06, color='#FFC107',
                                   transform=ax.transAxes, zorder=2)
                ax.add_patch(circle)
                
                # Badge icon
                ax.text(badge_x, badges_y + 0.01, badge.get("icon", "⭐"),
                       ha='center', va='center', fontsize=24,
                       transform=ax.transAxes, zorder=3)
                
                # Badge name
                ax.text(badge_x, badges_y - 0.08, badge.get("name", "Badge"),
                       ha='center', va='top', fontsize=9, fontweight='bold',
                       transform=ax.transAxes)
                
                # Earned date (simplified)
                earned_date = badge.get("earned_date", "")
                if earned_date:
                    # Extract just the date part
                    date_display = earned_date[:10] if len(earned_date) >= 10 else earned_date
                    ax.text(badge_x, badges_y - 0.12, date_display,
                           ha='center', va='top', fontsize=7, color='gray',
                           transform=ax.transAxes)
        else:
            ax.text(0.5, badges_y, "Keep playing to earn badges! 🌟",
                   ha='center', va='center', fontsize=12, color='gray',
                   transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # BOTTOM LEFT: Questions Answered
        # ═══════════════════════════════════════════════════════════════
        
        questions_x, questions_y = 0.25, 0.25
        
        ax.text(questions_x, questions_y + 0.10, "Questions Answered",
               ha='center', va='center', fontsize=14, fontweight='bold',
               transform=ax.transAxes)
        
        correct = questions_answered.get("correct", 0)
        total = questions_answered.get("total", 0)
        today = questions_answered.get("today", 0)
        
        # Display correct/total
        ax.text(questions_x, questions_y, f"{correct} / {total}",
               ha='center', va='center', fontsize=24, fontweight='bold',
               color='#2196F3', transform=ax.transAxes)
        
        # Display today's count
        if today > 0:
            ax.text(questions_x, questions_y - 0.08, f"{today} today! 🎉",
                   ha='center', va='center', fontsize=11, color='#4CAF50',
                   transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # BOTTOM RIGHT: Best Streak
        # ═══════════════════════════════════════════════════════════════
        
        streak_x, streak_y = 0.75, 0.25
        
        ax.text(streak_x, streak_y + 0.10, "Best Streak",
               ha='center', va='center', fontsize=14, fontweight='bold',
               transform=ax.transAxes)
        
        all_time_streak = best_streak.get("all_time", 0)
        today_streak = best_streak.get("today", 0)
        
        # Display all-time streak with fire emoji
        ax.text(streak_x, streak_y, f"🔥 {all_time_streak} days",
               ha='center', va='center', fontsize=20, fontweight='bold',
               color='#FF5722', transform=ax.transAxes)
        
        # Display today's streak
        if today_streak > 0:
            ax.text(streak_x, streak_y - 0.08, f"{today_streak} days today!",
                   ha='center', va='center', fontsize=11, color='#4CAF50',
                   transform=ax.transAxes)
    
    def render_per_module_mini_stats(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render per-module mini stats.
        
        Displays:
        - Star rating (1-3 stars from accuracy)
        - Sessions played count
        - Last played date
        - Recommended next module with special border
        
        Uses module icons/colors for visual appeal.
        
        Args:
            ax: Matplotlib axes object to render on
            data: per_module_stats data dictionary
        """
        from matplotlib.patches import FancyBboxPatch
        
        # Clear the axes
        ax.clear()
        ax.axis('off')
        
        # Extract data
        modules_data = data.get("modules", {})
        recommended_next = data.get("recommended_next", {})
        recommended_module = recommended_next.get("module", "")
        recommended_reason = recommended_next.get("reason", "")
        
        # Define module display info
        module_info = {
            "ball_tracking": {"name": "Ball Tracking", "icon": "🎯", "color": "#2196F3"},
            "grab_sort": {"name": "Grab & Sort", "icon": "🎨", "color": "#9C27B0"},
            "reading": {"name": "Reading", "icon": "📚", "color": "#4CAF50"},
            "empathy_training": {"name": "Empathy", "icon": "💖", "color": "#E91E63"},
            "whos_that": {"name": "Who's That", "icon": "🤔", "color": "#FF9800"},
            "pose_matching": {"name": "Pose Match", "icon": "🤸", "color": "#00BCD4"},
            "memory_game": {"name": "Memory", "icon": "🧠", "color": "#673AB7"}
        }
        
        # Title
        ax.text(0.5, 0.95, "Your Modules",
               ha='center', va='top', fontsize=16, fontweight='bold',
               transform=ax.transAxes)
        
        # Display recommended module at top if available
        if recommended_module and recommended_reason:
            rec_y = 0.88
            
            # Draw special border for recommended module
            rec_box = FancyBboxPatch((0.1, rec_y - 0.05), 0.8, 0.08,
                                    boxstyle="round,pad=0.01",
                                    facecolor='#FFF9C4', edgecolor='#FFC107',
                                    linewidth=3, transform=ax.transAxes)
            ax.add_patch(rec_box)
            
            # Recommended text
            rec_info = module_info.get(recommended_module, {"name": recommended_module, "icon": "⭐"})
            ax.text(0.5, rec_y, f"Try Next: {rec_info['icon']} {rec_info['name']}",
                   ha='center', va='center', fontsize=12, fontweight='bold',
                   transform=ax.transAxes)
            
            ax.text(0.5, rec_y - 0.03, recommended_reason,
                   ha='center', va='center', fontsize=9, style='italic',
                   transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # MODULE GRID (3 columns x 3 rows for 7 modules)
        # ═══════════════════════════════════════════════════════════════
        
        if not modules_data:
            ax.text(0.5, 0.5, "Play some games to see your stats! 🎮",
                   ha='center', va='center', fontsize=14, color='gray',
                   transform=ax.transAxes)
            return
        
        # Layout: 3 columns, up to 3 rows
        cols = 3
        col_width = 0.28
        col_spacing = 0.33
        row_height = 0.22
        row_spacing = 0.25
        
        start_x = 0.08
        start_y = 0.70
        
        # Get all modules (sorted by name for consistency)
        all_modules = sorted(modules_data.keys())
        
        for i, module_name in enumerate(all_modules):
            module_data = modules_data[module_name]
            info = module_info.get(module_name, {"name": module_name, "icon": "⭐", "color": "#9E9E9E"})
            
            # Calculate position
            row = i // cols
            col = i % cols
            
            box_x = start_x + col * col_spacing
            box_y = start_y - row * row_spacing
            
            # Draw module box
            box = FancyBboxPatch((box_x, box_y - row_height), col_width, row_height,
                                boxstyle="round,pad=0.01",
                                facecolor='white', edgecolor=info['color'],
                                linewidth=2, transform=ax.transAxes)
            ax.add_patch(box)
            
            # Module icon and name
            ax.text(box_x + col_width/2, box_y - 0.02,
                   f"{info['icon']} {info['name']}",
                   ha='center', va='top', fontsize=11, fontweight='bold',
                   color=info['color'], transform=ax.transAxes)
            
            # Star rating
            star_rating = module_data.get("star_rating", 1)
            stars = "⭐" * star_rating + "☆" * (3 - star_rating)
            
            ax.text(box_x + col_width/2, box_y - 0.08,
                   stars,
                   ha='center', va='top', fontsize=14,
                   transform=ax.transAxes)
            
            # Sessions played
            sessions_played = module_data.get("sessions_played", 0)
            ax.text(box_x + col_width/2, box_y - 0.13,
                   f"{sessions_played} sessions",
                   ha='center', va='top', fontsize=9,
                   transform=ax.transAxes)
            
            # Last played (simplified date)
            last_played = module_data.get("last_played", "Never")
            if last_played and last_played != "Never":
                # Extract just the date part
                last_played_display = last_played[:10] if len(last_played) >= 10 else last_played
            else:
                last_played_display = "Never"
            
            ax.text(box_x + col_width/2, box_y - 0.17,
                   f"Last: {last_played_display}",
                   ha='center', va='top', fontsize=7, color='gray',
                   transform=ax.transAxes)
