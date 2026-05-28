"""
Teacher Dashboard — Generate 4-Tier Analytics Dashboard for Teachers
=====================================================================
Generates comprehensive teacher dashboard with class overview, module performance,
module-specific signals, and per-student breakdown.

Based on research-backed visualizations for early childhood education.
"""

import os
import sys
from typing import Dict, List, Any, Optional, TypedDict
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

class TeacherDashboardData(TypedDict):
    """Complete data structure for teacher dashboard rendering."""
    class_overview: Dict[str, Any]
    module_performance: Dict[str, Any]
    module_specific_signals: Dict[str, Any]
    per_student_breakdown: Dict[str, Any]


# ═══════════════════════════════════════════════════════════════
# TEACHER DASHBOARD
# ═══════════════════════════════════════════════════════════════

class TeacherDashboard:
    """Generate comprehensive 4-tier teacher dashboard as PNG image."""
    
    def __init__(self, analytics: SessionAnalytics, engine: AnalyticsEngine):
        """Initialize with analytics and engine instances.
        
        Args:
            analytics: SessionAnalytics instance for data access
            engine: AnalyticsEngine instance for predictive signals
        """
        self.analytics = analytics
        self.engine = engine
    
    def generate(self, child_id: str, save_path: Optional[str] = None) -> str:
        """Generate complete teacher dashboard PNG.
        
        Args:
            child_id: Unique identifier for the child
            save_path: Optional custom save path. If None, uses default:
                      data/reports/{student_name}/teacher_dashboard.png
        
        Returns:
            File path to generated PNG
            
        Preconditions:
            - child_id exists in session data
            - At least one session has been logged for the child
            
        Postconditions:
            - PNG file is created at save_path
            - File size is reasonable (>10KB, <5MB)
            - Figure is closed to free memory
        """
        import os
        import re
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
                save_path = os.path.join(reports_dir, "teacher_dashboard.png")
            
            # Step 3: Prepare data for all 4 tiers
            
            # Get all students for class aggregates (for now, just use this student)
            # In a real implementation, you'd get all students in the class
            child_ids = [child_id]
            
            # Compute class aggregates
            class_aggregates = self.engine.compute_class_aggregates(child_ids)
            
            # Get complete dashboard data
            complete_data = self.analytics.get_complete_dashboard_data(child_id)
            
            # Get predictive signals
            predictive_signals = self.engine.compute_predictive_signals(child_id)
            
            # Prepare Tier 1: Class Overview data
            class_overview_data = {
                "avg_accuracy_per_module": class_aggregates.get("avg_accuracy_per_module", {}),
                "avg_accuracy_per_week": class_aggregates.get("avg_accuracy_per_week", []),
                "sessions_completed_count": class_aggregates.get("sessions_completed_count", 0),
                "sessions_completed_trend": class_aggregates.get("sessions_completed_trend", "stable"),
                "students_at_risk": class_aggregates.get("students_at_risk", []),
                "avg_session_duration_vs_target": class_aggregates.get("avg_session_duration_vs_target", {})
            }
            
            # Prepare Tier 2: Module Performance data
            accuracy_metrics = complete_data.get("accuracy", {})
            speed_metrics = complete_data.get("speed", {})
            
            # Build accuracy heatmap (modules x students)
            # For single student, create list with one value per module
            accuracy_heatmap = {}
            per_module_accuracy = accuracy_metrics.get("per_module_accuracy", {})
            for module, acc in per_module_accuracy.items():
                accuracy_heatmap[module] = [acc / 100.0]  # Single student (convert % to decimal fraction)
            
            # Build avg_time_to_answer
            avg_time_to_answer = {}
            per_module_speed = speed_metrics.get("per_module_avg_time", {})
            for module, time_val in per_module_speed.items():
                avg_time_to_answer[module] = {child_id: time_val}
            
            # Build difficulty_reached (placeholder - would need to extract from sessions)
            difficulty_reached = {}
            
            module_performance_data = {
                "accuracy_heatmap": accuracy_heatmap,
                "avg_time_to_answer": avg_time_to_answer,
                "difficulty_reached": difficulty_reached
            }
            
            # Prepare Tier 3: Module-Specific Signals data
            pattern_metrics = complete_data.get("pattern", {})
            
            module_specific_signals_data = {
                "emotion_confusion_matrix": pattern_metrics.get("emotion_confusion_matrix", {}),
                "clue_dependency": pattern_metrics.get("clue_dependency", {}),
                "wrong_bin_map": pattern_metrics.get("wrong_category_pattern", {})
            }
            
            # Prepare Tier 4: Per-Student Breakdown data
            # Get recent sessions for sparkline
            sessions = self.analytics.logger.get_sessions(child_id=child_id)
            
            # Extract last 7 days of accuracy for sparkline
            sparkline = []
            for session in sessions[:7]:  # Last 7 sessions
                accuracy_pct = self.analytics._extract_accuracy_pct(session)
                
                if accuracy_pct is not None:
                    accuracy = accuracy_pct / 100.0
                    # Validate bounds
                    if 0.0 <= accuracy <= 1.0:
                        sparkline.append(accuracy)
            
            # Reverse to get chronological order (oldest to newest)
            sparkline = list(reversed(sparkline))
            
            # Find weakest module
            weakest_module = "N/A"
            min_accuracy = 100.0
            for module, acc in per_module_accuracy.items():
                if acc < min_accuracy:
                    min_accuracy = acc
                    weakest_module = module
            
            # Get last active date
            last_active = "N/A"
            if sessions:
                last_session = sessions[0]
                last_active = last_session.get("date", "N/A")
            
            # Calculate streak (placeholder - would need proper implementation)
            streak = 0
            
            per_student_breakdown_data = {
                "students": [
                    {
                        "name": student_name,
                        "accuracy": accuracy_metrics.get("overall_accuracy_pct", 0.0) / 100.0,
                        "streak": streak,
                        "weakest_module": weakest_module,
                        "last_active": last_active,
                        "sparkline": sparkline,
                        "anomaly_flag": predictive_signals.get("anomaly_detected", False)
                    }
                ]
            }
            
            # Step 4: Create 4-panel figure layout
            fig = plt.figure(figsize=(16, 12))
            
            # Create 4 subplots (2x2 grid)
            ax1 = plt.subplot(2, 2, 1)  # Top-left: Class Overview
            ax2 = plt.subplot(2, 2, 2)  # Top-right: Module Performance
            ax3 = plt.subplot(2, 2, 3)  # Bottom-left: Module-Specific Signals
            ax4 = plt.subplot(2, 2, 4)  # Bottom-right: Per-Student Breakdown
            
            # Add main title
            fig.suptitle(f"Teacher Dashboard - {student_name}", 
                        fontsize=18, fontweight='bold', y=0.98)
            
            # Step 5: Call all render methods
            self.render_class_overview(ax1, class_overview_data)
            self.render_module_performance(ax2, module_performance_data)
            self.render_module_specific_signals(ax3, module_specific_signals_data)
            self.render_per_student_breakdown(ax4, per_student_breakdown_data)
            
            # Adjust layout to prevent overlap
            plt.tight_layout(rect=[0, 0, 1, 0.97])
            
            # Step 6: Save figure as PNG
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            
            # Step 7: Close figure to free memory
            plt.close(fig)
            
            # Validate file was created
            if not os.path.exists(save_path):
                raise FileNotFoundError(f"Failed to create dashboard at {save_path}")
            
            # Validate file size
            file_size = os.path.getsize(save_path)
            if file_size < 10 * 1024:  # Less than 10KB
                print(f"Warning: Dashboard file size is very small ({file_size} bytes)")
            elif file_size > 5 * 1024 * 1024:  # More than 5MB
                print(f"Warning: Dashboard file size is very large ({file_size} bytes)")
            
            return save_path
            
        except Exception as e:
            # Log error and re-raise
            print(f"Error generating teacher dashboard for child_id '{child_id}': {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def render_class_overview(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 1: Class Overview (4 metrics).
        
        Displays:
        - Average accuracy per module (bar chart with green/red color coding)
        - Average accuracy per week (line chart with trend arrow)
        - Sessions completed count with trend indicator
        - Students at risk list with red highlighting
        - Average session duration vs target comparison
        
        Args:
            ax: Matplotlib axes object to render on
            data: class_overview data dictionary
        """
        import numpy as np
        
        # Clear the axes
        ax.clear()
        ax.axis('off')
        
        # Create 2x2 subplot grid within this axes
        # We'll manually position elements using text and patches
        
        # Define layout positions (normalized coordinates 0-1)
        # Top-left: Avg Accuracy per Module
        # Top-right: Avg Accuracy per Week
        # Bottom-left: Sessions Completed
        # Bottom-right: Students at Risk & Duration
        
        # ═══════════════════════════════════════════════════════════════
        # TOP-LEFT: Average Accuracy per Module (Bar Chart)
        # ═══════════════════════════════════════════════════════════════
        
        avg_accuracy_per_module = data.get("avg_accuracy_per_module", {})
        
        if avg_accuracy_per_module:
            # Position for top-left quadrant
            x_start, y_start = 0.05, 0.55
            width, height = 0.40, 0.40
            
            # Create mini axes for bar chart
            from matplotlib.patches import Rectangle
            
            # Title
            ax.text(x_start + width/2, y_start + height + 0.02, 
                   "Average Accuracy per Module", 
                   ha='center', va='bottom', fontsize=10, fontweight='bold',
                   transform=ax.transAxes)
            
            # Draw bars
            modules = list(avg_accuracy_per_module.keys())
            accuracies = list(avg_accuracy_per_module.values())
            
            bar_height = height / max(len(modules), 1) * 0.7
            bar_spacing = height / max(len(modules), 1)
            
            for i, (module, accuracy) in enumerate(zip(modules, accuracies)):
                # Determine color: Green if >75%, Red if <60%, Yellow otherwise
                if accuracy >= 0.75:
                    color = '#4CAF50'  # Green
                elif accuracy < 0.60:
                    color = '#F44336'  # Red
                else:
                    color = '#FFC107'  # Yellow
                
                # Draw bar
                bar_y = y_start + height - (i + 1) * bar_spacing + bar_spacing * 0.15
                bar_width = accuracy * width * 0.7
                
                rect = Rectangle((x_start, bar_y), bar_width, bar_height,
                               facecolor=color, edgecolor='black', linewidth=0.5,
                               transform=ax.transAxes)
                ax.add_patch(rect)
                
                # Module name (truncate if too long)
                module_display = module.replace('_', ' ').title()
                if len(module_display) > 15:
                    module_display = module_display[:12] + "..."
                
                ax.text(x_start - 0.02, bar_y + bar_height/2, module_display,
                       ha='right', va='center', fontsize=8,
                       transform=ax.transAxes)
                
                # Accuracy percentage
                ax.text(x_start + bar_width + 0.01, bar_y + bar_height/2, 
                       f"{accuracy:.0%}",
                       ha='left', va='center', fontsize=8, fontweight='bold',
                       transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # TOP-RIGHT: Average Accuracy per Week (Line Chart)
        # ═══════════════════════════════════════════════════════════════
        
        avg_accuracy_per_week = data.get("avg_accuracy_per_week", [])
        
        if avg_accuracy_per_week and any(acc > 0 for acc in avg_accuracy_per_week):
            x_start, y_start = 0.55, 0.55
            width, height = 0.40, 0.40
            
            # Title
            ax.text(x_start + width/2, y_start + height + 0.02,
                   "Weekly Accuracy Trend",
                   ha='center', va='bottom', fontsize=10, fontweight='bold',
                   transform=ax.transAxes)
            
            # Draw line chart
            weeks = list(range(1, len(avg_accuracy_per_week) + 1))
            
            # Normalize to chart area
            x_positions = [x_start + (i / (len(weeks) - 1 if len(weeks) > 1 else 1)) * width 
                          for i in range(len(weeks))]
            y_positions = [y_start + (acc * height * 0.8) for acc in avg_accuracy_per_week]
            
            # Draw line
            for i in range(len(x_positions) - 1):
                ax.plot([x_positions[i], x_positions[i+1]], 
                       [y_positions[i], y_positions[i+1]],
                       color='#2196F3', linewidth=2, transform=ax.transAxes)
            
            # Draw points
            for x, y, acc in zip(x_positions, y_positions, avg_accuracy_per_week):
                ax.plot(x, y, 'o', color='#2196F3', markersize=6, 
                       transform=ax.transAxes)
                ax.text(x, y - 0.03, f"{acc:.0%}", ha='center', va='top',
                       fontsize=7, transform=ax.transAxes)
            
            # Week labels
            for i, x in enumerate(x_positions):
                ax.text(x, y_start - 0.02, f"W{i+1}", ha='center', va='top',
                       fontsize=7, transform=ax.transAxes)
            
            # Trend arrow
            if len(avg_accuracy_per_week) >= 2:
                trend_change = avg_accuracy_per_week[-1] - avg_accuracy_per_week[0]
                if trend_change > 0.05:
                    arrow = "↑"
                    arrow_color = '#4CAF50'
                elif trend_change < -0.05:
                    arrow = "↓"
                    arrow_color = '#F44336'
                else:
                    arrow = "→"
                    arrow_color = '#FFC107'
                
                ax.text(x_start + width + 0.02, y_start + height/2, arrow,
                       ha='left', va='center', fontsize=20, color=arrow_color,
                       transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # BOTTOM-LEFT: Sessions Completed
        # ═══════════════════════════════════════════════════════════════
        
        sessions_completed_count = data.get("sessions_completed_count", 0)
        sessions_completed_trend = data.get("sessions_completed_trend", "stable")
        
        x_start, y_start = 0.05, 0.05
        width, height = 0.40, 0.40
        
        # Title
        ax.text(x_start + width/2, y_start + height + 0.02,
               "Sessions Completed",
               ha='center', va='bottom', fontsize=10, fontweight='bold',
               transform=ax.transAxes)
        
        # Large count display
        ax.text(x_start + width/2, y_start + height * 0.6,
               str(sessions_completed_count),
               ha='center', va='center', fontsize=32, fontweight='bold',
               color='#2196F3', transform=ax.transAxes)
        
        # Trend indicator
        trend_symbols = {
            "increasing": ("↑", '#4CAF50'),
            "decreasing": ("↓", '#F44336'),
            "stable": ("→", '#FFC107')
        }
        symbol, color = trend_symbols.get(sessions_completed_trend, ("→", '#FFC107'))
        
        ax.text(x_start + width/2, y_start + height * 0.3,
               f"{symbol} {sessions_completed_trend.title()}",
               ha='center', va='center', fontsize=12, color=color,
               transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # BOTTOM-RIGHT: Students at Risk & Duration
        # ═══════════════════════════════════════════════════════════════
        
        students_at_risk = data.get("students_at_risk", [])
        avg_session_duration = data.get("avg_session_duration_vs_target", {})
        
        x_start, y_start = 0.55, 0.05
        width, height = 0.40, 0.40
        
        # Title
        ax.text(x_start + width/2, y_start + height + 0.02,
               "Students at Risk & Duration",
               ha='center', va='bottom', fontsize=10, fontweight='bold',
               transform=ax.transAxes)
        
        # Students at risk
        ax.text(x_start + 0.02, y_start + height * 0.75,
               "At Risk:",
               ha='left', va='top', fontsize=9, fontweight='bold',
               transform=ax.transAxes)
        
        if students_at_risk:
            risk_text = f"{len(students_at_risk)} student(s)"
            ax.text(x_start + 0.02, y_start + height * 0.60,
                   risk_text,
                   ha='left', va='top', fontsize=9, color='#F44336',
                   transform=ax.transAxes)
        else:
            ax.text(x_start + 0.02, y_start + height * 0.60,
                   "None ✓",
                   ha='left', va='top', fontsize=9, color='#4CAF50',
                   transform=ax.transAxes)
        
        # Session duration comparison
        if avg_session_duration:
            actual = avg_session_duration.get("actual", 0)
            target = avg_session_duration.get("target", 300)
            
            ax.text(x_start + 0.02, y_start + height * 0.40,
                   "Avg Duration:",
                   ha='left', va='top', fontsize=9, fontweight='bold',
                   transform=ax.transAxes)
            
            # Convert seconds to minutes for display
            actual_min = actual / 60
            target_min = target / 60
            
            duration_text = f"{actual_min:.1f} min"
            duration_color = '#4CAF50' if actual >= target * 0.8 else '#FFC107'
            
            ax.text(x_start + 0.02, y_start + height * 0.25,
                   duration_text,
                   ha='left', va='top', fontsize=9, color=duration_color,
                   transform=ax.transAxes)
            
            ax.text(x_start + 0.02, y_start + height * 0.15,
                   f"(Target: {target_min:.1f} min)",
                   ha='left', va='top', fontsize=7, color='gray',
                   transform=ax.transAxes)
    
    def render_module_performance(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 2: Module Performance (heatmap + time-to-answer).
        
        Displays:
        - Accuracy heatmap (modules x students) with green-yellow-red gradient
        - Average time to answer per module per student
        - Difficulty reached distribution (easy/medium/hard)
        
        Args:
            ax: Matplotlib axes object to render on
            data: module_performance data dictionary
        """
        import numpy as np
        from matplotlib.patches import Rectangle
        
        # Clear the axes
        ax.clear()
        ax.axis('off')
        
        # Extract data
        accuracy_heatmap = data.get("accuracy_heatmap", {})
        avg_time_to_answer = data.get("avg_time_to_answer", {})
        difficulty_reached = data.get("difficulty_reached", {})
        
        # Handle empty data gracefully
        if not accuracy_heatmap and not avg_time_to_answer and not difficulty_reached:
            ax.text(0.5, 0.5, "No module performance data available",
                   ha='center', va='center', fontsize=14, color='gray',
                   transform=ax.transAxes)
            return
        
        # ═══════════════════════════════════════════════════════════════
        # LEFT SIDE: Accuracy Heatmap (modules x students)
        # ═══════════════════════════════════════════════════════════════
        
        if accuracy_heatmap:
            x_start, y_start = 0.05, 0.15
            width, height = 0.55, 0.70
            
            # Title
            ax.text(x_start + width/2, y_start + height + 0.05,
                   "Accuracy Heatmap (Modules × Students)",
                   ha='center', va='bottom', fontsize=11, fontweight='bold',
                   transform=ax.transAxes)
            
            # Get modules and student counts
            modules = list(accuracy_heatmap.keys())
            num_modules = len(modules)
            
            # Determine max number of students across all modules
            max_students = max(len(accuracy_heatmap[m]) for m in modules) if modules else 0
            
            if num_modules > 0 and max_students > 0:
                # Calculate cell dimensions
                cell_height = height / num_modules
                cell_width = width / max_students
                
                # Draw heatmap cells
                for i, module in enumerate(modules):
                    accuracies = accuracy_heatmap[module]
                    
                    # Module label (truncate if too long)
                    module_display = module.replace('_', ' ').title()
                    if len(module_display) > 18:
                        module_display = module_display[:15] + "..."
                    
                    # Draw module label on the left
                    label_y = y_start + height - (i + 0.5) * cell_height
                    ax.text(x_start - 0.02, label_y, module_display,
                           ha='right', va='center', fontsize=8,
                           transform=ax.transAxes)
                    
                    # Draw cells for each student
                    for j, accuracy in enumerate(accuracies):
                        # Determine color based on accuracy
                        # Green (>75%), Yellow (60-75%), Red (<60%)
                        if accuracy >= 0.75:
                            color = '#4CAF50'  # Green
                        elif accuracy >= 0.60:
                            color = '#FFC107'  # Yellow
                        else:
                            color = '#F44336'  # Red
                        
                        # Calculate cell position
                        cell_x = x_start + j * cell_width
                        cell_y = y_start + height - (i + 1) * cell_height
                        
                        # Draw cell
                        rect = Rectangle((cell_x, cell_y), cell_width * 0.95, cell_height * 0.95,
                                       facecolor=color, edgecolor='white', linewidth=1,
                                       transform=ax.transAxes)
                        ax.add_patch(rect)
                        
                        # Add accuracy text in cell
                        text_x = cell_x + cell_width * 0.475
                        text_y = cell_y + cell_height * 0.5
                        ax.text(text_x, text_y, f"{accuracy:.0%}",
                               ha='center', va='center', fontsize=7, fontweight='bold',
                               color='white', transform=ax.transAxes)
                
                # Draw student column headers (S1, S2, S3, ...)
                for j in range(max_students):
                    header_x = x_start + (j + 0.5) * cell_width
                    header_y = y_start + height + 0.02
                    ax.text(header_x, header_y, f"S{j+1}",
                           ha='center', va='bottom', fontsize=7, fontweight='bold',
                           transform=ax.transAxes)
                
                # Add color legend
                legend_y = y_start - 0.05
                legend_items = [
                    ("High (≥75%)", '#4CAF50'),
                    ("Medium (60-75%)", '#FFC107'),
                    ("Low (<60%)", '#F44336')
                ]
                
                legend_x = x_start
                for label, color in legend_items:
                    # Draw color box
                    rect = Rectangle((legend_x, legend_y), 0.03, 0.03,
                                   facecolor=color, edgecolor='black', linewidth=0.5,
                                   transform=ax.transAxes)
                    ax.add_patch(rect)
                    
                    # Draw label
                    ax.text(legend_x + 0.035, legend_y + 0.015, label,
                           ha='left', va='center', fontsize=7,
                           transform=ax.transAxes)
                    
                    legend_x += 0.18
        
        # ═══════════════════════════════════════════════════════════════
        # RIGHT SIDE TOP: Average Time to Answer
        # ═══════════════════════════════════════════════════════════════
        
        if avg_time_to_answer:
            x_start, y_start = 0.65, 0.50
            width, height = 0.30, 0.35
            
            # Title
            ax.text(x_start + width/2, y_start + height + 0.05,
                   "Avg Time to Answer (sec)",
                   ha='center', va='bottom', fontsize=10, fontweight='bold',
                   transform=ax.transAxes)
            
            # Flatten the data for display
            # Format: module: {student_id: time}
            display_data = []
            for module, student_times in avg_time_to_answer.items():
                if isinstance(student_times, dict):
                    # Average across all students for this module
                    avg_time = sum(student_times.values()) / len(student_times) if student_times else 0
                    display_data.append((module, avg_time))
            
            if display_data:
                # Sort by time (highest first)
                display_data.sort(key=lambda x: x[1], reverse=True)
                
                # Limit to top 5 modules
                display_data = display_data[:5]
                
                bar_height = height / max(len(display_data), 1) * 0.7
                bar_spacing = height / max(len(display_data), 1)
                
                for i, (module, avg_time) in enumerate(display_data):
                    # Module name (truncate if too long)
                    module_display = module.replace('_', ' ').title()
                    if len(module_display) > 15:
                        module_display = module_display[:12] + "..."
                    
                    # Draw bar
                    bar_y = y_start + height - (i + 1) * bar_spacing + bar_spacing * 0.15
                    
                    # Normalize bar width (max 10 seconds = full width)
                    max_time = 10.0
                    bar_width = min(avg_time / max_time, 1.0) * width * 0.6
                    
                    # Color based on time (fast=green, slow=red)
                    if avg_time < 3.0:
                        color = '#4CAF50'  # Green (fast)
                    elif avg_time < 6.0:
                        color = '#FFC107'  # Yellow (medium)
                    else:
                        color = '#F44336'  # Red (slow)
                    
                    rect = Rectangle((x_start, bar_y), bar_width, bar_height,
                                   facecolor=color, edgecolor='black', linewidth=0.5,
                                   transform=ax.transAxes)
                    ax.add_patch(rect)
                    
                    # Module name
                    ax.text(x_start - 0.02, bar_y + bar_height/2, module_display,
                           ha='right', va='center', fontsize=7,
                           transform=ax.transAxes)
                    
                    # Time value
                    ax.text(x_start + bar_width + 0.01, bar_y + bar_height/2,
                           f"{avg_time:.1f}s",
                           ha='left', va='center', fontsize=7, fontweight='bold',
                           transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # RIGHT SIDE BOTTOM: Difficulty Reached Distribution
        # ═══════════════════════════════════════════════════════════════
        
        if difficulty_reached:
            x_start, y_start = 0.65, 0.15
            width, height = 0.30, 0.30
            
            # Title
            ax.text(x_start + width/2, y_start + height + 0.05,
                   "Difficulty Distribution",
                   ha='center', va='bottom', fontsize=10, fontweight='bold',
                   transform=ax.transAxes)
            
            # Aggregate difficulty across all modules
            total_easy = 0
            total_medium = 0
            total_hard = 0
            
            for module, difficulties in difficulty_reached.items():
                if isinstance(difficulties, dict):
                    total_easy += difficulties.get("easy", 0)
                    total_medium += difficulties.get("medium", 0)
                    total_hard += difficulties.get("hard", 0)
            
            total = total_easy + total_medium + total_hard
            
            if total > 0:
                # Calculate percentages
                pct_easy = total_easy / total
                pct_medium = total_medium / total
                pct_hard = total_hard / total
                
                # Draw stacked bar chart
                bar_y = y_start + height * 0.4
                bar_height = height * 0.3
                
                # Easy (green)
                easy_width = pct_easy * width * 0.8
                rect = Rectangle((x_start, bar_y), easy_width, bar_height,
                               facecolor='#4CAF50', edgecolor='black', linewidth=0.5,
                               transform=ax.transAxes)
                ax.add_patch(rect)
                
                if pct_easy > 0.1:  # Only show label if segment is large enough
                    ax.text(x_start + easy_width/2, bar_y + bar_height/2,
                           f"Easy\n{pct_easy:.0%}",
                           ha='center', va='center', fontsize=7, fontweight='bold',
                           color='white', transform=ax.transAxes)
                
                # Medium (yellow)
                medium_width = pct_medium * width * 0.8
                medium_x = x_start + easy_width
                rect = Rectangle((medium_x, bar_y), medium_width, bar_height,
                               facecolor='#FFC107', edgecolor='black', linewidth=0.5,
                               transform=ax.transAxes)
                ax.add_patch(rect)
                
                if pct_medium > 0.1:
                    ax.text(medium_x + medium_width/2, bar_y + bar_height/2,
                           f"Med\n{pct_medium:.0%}",
                           ha='center', va='center', fontsize=7, fontweight='bold',
                           color='white', transform=ax.transAxes)
                
                # Hard (red)
                hard_width = pct_hard * width * 0.8
                hard_x = medium_x + medium_width
                rect = Rectangle((hard_x, bar_y), hard_width, bar_height,
                               facecolor='#F44336', edgecolor='black', linewidth=0.5,
                               transform=ax.transAxes)
                ax.add_patch(rect)
                
                if pct_hard > 0.1:
                    ax.text(hard_x + hard_width/2, bar_y + bar_height/2,
                           f"Hard\n{pct_hard:.0%}",
                           ha='center', va='center', fontsize=7, fontweight='bold',
                           color='white', transform=ax.transAxes)
                
                # Legend below
                legend_y = y_start + height * 0.1
                ax.text(x_start + width * 0.4, legend_y,
                       f"Total Sessions: {int(total)}",
                       ha='center', va='center', fontsize=7,
                       transform=ax.transAxes)
            else:
                # No difficulty data
                ax.text(x_start + width/2, y_start + height/2,
                       "No difficulty data",
                       ha='center', va='center', fontsize=8, color='gray',
                       transform=ax.transAxes)
    
    def render_module_specific_signals(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 3: Module-Specific Signals.
        
        Displays:
        - Emotion confusion matrix (Empathy Training)
        - Clue dependency score with quadrant visualization (Who's That)
        - Wrong-bin map as bar chart (Grab & Sort)
        
        Handles empty data gracefully with "No data" message.
        
        Args:
            ax: Matplotlib axes object to render on
            data: module_specific_signals data dictionary
        """
        from matplotlib.patches import Rectangle
        
        # Clear the axes
        ax.clear()
        ax.axis('off')
        
        # Extract data
        emotion_confusion_matrix = data.get("emotion_confusion_matrix", {})
        clue_dependency = data.get("clue_dependency", {})
        wrong_bin_map = data.get("wrong_bin_map", {})
        
        # Check if we have any data at all
        has_data = bool(emotion_confusion_matrix or clue_dependency or wrong_bin_map)
        
        if not has_data:
            ax.text(0.5, 0.5, "No module-specific data available",
                   ha='center', va='center', fontsize=14, color='gray',
                   transform=ax.transAxes)
            return
        
        # ═══════════════════════════════════════════════════════════════
        # LEFT: Emotion Confusion Matrix (Empathy Training)
        # ═══════════════════════════════════════════════════════════════
        
        x_start, y_start = 0.05, 0.15
        width, height = 0.28, 0.70
        
        # Title
        ax.text(x_start + width/2, y_start + height + 0.05,
               "Emotion Confusion\n(Empathy Training)",
               ha='center', va='bottom', fontsize=10, fontweight='bold',
               transform=ax.transAxes)
        
        if emotion_confusion_matrix:
            # Flatten the confusion matrix for display
            # Format: shown_emotion → confused_with_emotion: count
            confusion_items = []
            for shown, confused_with in emotion_confusion_matrix.items():
                for chosen, count in confused_with.items():
                    confusion_items.append((shown, chosen, count))
            
            # Sort by count (highest first)
            confusion_items.sort(key=lambda x: x[2], reverse=True)
            
            # Limit to top 8 confusions
            confusion_items = confusion_items[:8]
            
            if confusion_items:
                # Calculate cell dimensions for heatmap
                num_items = len(confusion_items)
                cell_height = height / max(num_items, 1) * 0.8
                
                for i, (shown, chosen, count) in enumerate(confusion_items):
                    # Calculate position
                    item_y = y_start + height - (i + 1) * (height / num_items)
                    
                    # Determine color intensity based on count (darker = more confusions)
                    # Normalize to 0-1 range (max count = darkest)
                    max_count = max(item[2] for item in confusion_items)
                    intensity = count / max_count if max_count > 0 else 0
                    
                    # Use red gradient (light to dark)
                    color_value = 1.0 - (intensity * 0.6)  # Range from 1.0 (light) to 0.4 (dark)
                    color = (1.0, color_value, color_value)  # RGB red gradient
                    
                    # Draw cell
                    cell_width = width * 0.85
                    rect = Rectangle((x_start, item_y), cell_width, cell_height,
                                   facecolor=color, edgecolor='black', linewidth=0.5,
                                   transform=ax.transAxes)
                    ax.add_patch(rect)
                    
                    # Truncate emotion names if too long
                    shown_display = shown.title()[:8]
                    chosen_display = chosen.title()[:8]
                    
                    # Display confusion pattern
                    text = f"{shown_display} → {chosen_display}"
                    ax.text(x_start + 0.01, item_y + cell_height/2, text,
                           ha='left', va='center', fontsize=7,
                           transform=ax.transAxes)
                    
                    # Display count
                    ax.text(x_start + cell_width - 0.01, item_y + cell_height/2,
                           f"{count}×",
                           ha='right', va='center', fontsize=7, fontweight='bold',
                           transform=ax.transAxes)
            else:
                ax.text(x_start + width/2, y_start + height/2,
                       "No confusions\n(All correct!)",
                       ha='center', va='center', fontsize=9, color='#4CAF50',
                       transform=ax.transAxes)
        else:
            ax.text(x_start + width/2, y_start + height/2,
                   "No data",
                   ha='center', va='center', fontsize=9, color='gray',
                   transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # CENTER: Clue Dependency (Who's That)
        # ═══════════════════════════════════════════════════════════════
        
        x_start, y_start = 0.37, 0.15
        width, height = 0.28, 0.70
        
        # Title
        ax.text(x_start + width/2, y_start + height + 0.05,
               "Clue Dependency\n(Who's That)",
               ha='center', va='bottom', fontsize=10, fontweight='bold',
               transform=ax.transAxes)
        
        if clue_dependency:
            avg_clues = clue_dependency.get("avg_clues_per_riddle", 0)
            high_dependency_students = clue_dependency.get("high_dependency_students", [])
            
            # Draw quadrant visualization
            # X-axis: avg_clues_per_riddle (0-3)
            # Quadrants: Low (0-1), Medium (1-2), High (2-3)
            
            # Draw quadrant background
            quad_x = x_start + width * 0.1
            quad_y = y_start + height * 0.3
            quad_width = width * 0.8
            quad_height = height * 0.4
            
            # Draw three zones (Low, Medium, High)
            # Low dependency (green)
            low_rect = Rectangle((quad_x, quad_y), quad_width * 0.33, quad_height,
                                facecolor='#E8F5E9', edgecolor='black', linewidth=0.5,
                                transform=ax.transAxes)
            ax.add_patch(low_rect)
            ax.text(quad_x + quad_width * 0.165, quad_y + quad_height + 0.02,
                   "Low", ha='center', va='bottom', fontsize=7,
                   transform=ax.transAxes)
            
            # Medium dependency (yellow)
            med_rect = Rectangle((quad_x + quad_width * 0.33, quad_y), quad_width * 0.33, quad_height,
                                facecolor='#FFF9C4', edgecolor='black', linewidth=0.5,
                                transform=ax.transAxes)
            ax.add_patch(med_rect)
            ax.text(quad_x + quad_width * 0.5, quad_y + quad_height + 0.02,
                   "Medium", ha='center', va='bottom', fontsize=7,
                   transform=ax.transAxes)
            
            # High dependency (red)
            high_rect = Rectangle((quad_x + quad_width * 0.66, quad_y), quad_width * 0.34, quad_height,
                                 facecolor='#FFEBEE', edgecolor='black', linewidth=0.5,
                                 transform=ax.transAxes)
            ax.add_patch(high_rect)
            ax.text(quad_x + quad_width * 0.83, quad_y + quad_height + 0.02,
                   "High", ha='center', va='bottom', fontsize=7,
                   transform=ax.transAxes)
            
            # Draw marker for avg_clues
            # Normalize to 0-1 range (0 clues = 0, 3 clues = 1)
            marker_pos = min(avg_clues / 3.0, 1.0)
            marker_x = quad_x + marker_pos * quad_width
            marker_y = quad_y + quad_height / 2
            
            # Draw marker (triangle)
            ax.plot(marker_x, marker_y, 'v', color='#2196F3', markersize=12,
                   transform=ax.transAxes)
            
            # Display avg_clues value
            ax.text(x_start + width/2, y_start + height * 0.15,
                   f"Avg Clues: {avg_clues:.1f}",
                   ha='center', va='center', fontsize=11, fontweight='bold',
                   color='#2196F3', transform=ax.transAxes)
            
            # Display high dependency students count
            if high_dependency_students:
                ax.text(x_start + width/2, y_start + height * 0.05,
                       f"{len(high_dependency_students)} student(s) need help",
                       ha='center', va='center', fontsize=8, color='#F44336',
                       transform=ax.transAxes)
            else:
                ax.text(x_start + width/2, y_start + height * 0.05,
                       "All students independent ✓",
                       ha='center', va='center', fontsize=8, color='#4CAF50',
                       transform=ax.transAxes)
        else:
            ax.text(x_start + width/2, y_start + height/2,
                   "No data",
                   ha='center', va='center', fontsize=9, color='gray',
                   transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # RIGHT: Wrong Bin Map (Grab & Sort)
        # ═══════════════════════════════════════════════════════════════
        
        x_start, y_start = 0.69, 0.15
        width, height = 0.28, 0.70
        
        # Title
        ax.text(x_start + width/2, y_start + height + 0.05,
               "Wrong Bin Patterns\n(Grab & Sort)",
               ha='center', va='bottom', fontsize=10, fontweight='bold',
               transform=ax.transAxes)
        
        if wrong_bin_map:
            # Sort by count (highest first)
            sorted_errors = sorted(wrong_bin_map.items(), key=lambda x: x[1], reverse=True)
            
            # Limit to top 8 errors
            sorted_errors = sorted_errors[:8]
            
            if sorted_errors:
                bar_height = height / max(len(sorted_errors), 1) * 0.7
                bar_spacing = height / max(len(sorted_errors), 1)
                
                # Find max count for normalization
                max_count = max(count for _, count in sorted_errors)
                
                for i, (error_pattern, count) in enumerate(sorted_errors):
                    # Calculate position
                    bar_y = y_start + height - (i + 1) * bar_spacing + bar_spacing * 0.15
                    
                    # Normalize bar width
                    bar_width = (count / max_count) * width * 0.6 if max_count > 0 else 0
                    
                    # Color based on count (more errors = darker red)
                    if count >= max_count * 0.7:
                        color = '#F44336'  # Dark red (high)
                    elif count >= max_count * 0.4:
                        color = '#FF9800'  # Orange (medium)
                    else:
                        color = '#FFC107'  # Yellow (low)
                    
                    # Draw bar
                    rect = Rectangle((x_start, bar_y), bar_width, bar_height,
                                   facecolor=color, edgecolor='black', linewidth=0.5,
                                   transform=ax.transAxes)
                    ax.add_patch(rect)
                    
                    # Truncate error pattern if too long
                    error_display = error_pattern
                    if len(error_display) > 12:
                        # Try to extract key parts (e.g., "apple→vehicles")
                        if '→' in error_display:
                            parts = error_display.split('→')
                            error_display = f"{parts[0][:5]}→{parts[1][:5]}"
                        else:
                            error_display = error_display[:12]
                    
                    # Display error pattern (on the left, outside bar)
                    ax.text(x_start - 0.01, bar_y + bar_height/2, error_display,
                           ha='right', va='center', fontsize=7,
                           transform=ax.transAxes)
                    
                    # Display count
                    ax.text(x_start + bar_width + 0.01, bar_y + bar_height/2,
                           f"{count}×",
                           ha='left', va='center', fontsize=7, fontweight='bold',
                           transform=ax.transAxes)
            else:
                ax.text(x_start + width/2, y_start + height/2,
                       "No errors\n(Perfect sorting!)",
                       ha='center', va='center', fontsize=9, color='#4CAF50',
                       transform=ax.transAxes)
        else:
            ax.text(x_start + width/2, y_start + height/2,
                   "No data",
                   ha='center', va='center', fontsize=9, color='gray',
                   transform=ax.transAxes)
    
    def render_per_student_breakdown(self, ax: Axes, data: Dict[str, Any]) -> None:
        """Render Tier 4: Per-Student Breakdown.
        
        Displays:
        - Table with columns: name, accuracy, streak, weakest_module, last_active
        - 7-day sparklines for each student
        - Anomaly flags with red indicator
        - Sorted by accuracy (lowest first to highlight at-risk)
        
        Args:
            ax: Matplotlib axes object to render on
            data: per_student_breakdown data dictionary
        """
        from matplotlib.patches import Rectangle
        
        # Clear the axes
        ax.clear()
        ax.axis('off')
        
        # Extract student data
        students = data.get("students", [])
        
        # Handle empty data gracefully
        if not students:
            ax.text(0.5, 0.5, "No student data available",
                   ha='center', va='center', fontsize=14, color='gray',
                   transform=ax.transAxes)
            return
        
        # Sort students by accuracy (lowest first to highlight at-risk)
        students_sorted = sorted(students, key=lambda s: s.get("accuracy", 0))
        
        # Limit to top 10 students for display
        students_sorted = students_sorted[:10]
        
        # ═══════════════════════════════════════════════════════════════
        # TABLE LAYOUT
        # ═══════════════════════════════════════════════════════════════
        
        # Define column positions (normalized 0-1)
        col_name_x = 0.05
        col_accuracy_x = 0.20
        col_streak_x = 0.32
        col_weakest_x = 0.42
        col_last_active_x = 0.60
        col_sparkline_x = 0.75
        col_anomaly_x = 0.92
        
        # Define row positions
        header_y = 0.92
        row_height = 0.80 / max(len(students_sorted), 1)
        
        # ═══════════════════════════════════════════════════════════════
        # HEADER ROW
        # ═══════════════════════════════════════════════════════════════
        
        headers = [
            (col_name_x, "Name"),
            (col_accuracy_x, "Accuracy"),
            (col_streak_x, "Streak"),
            (col_weakest_x, "Weakest"),
            (col_last_active_x, "Last Active"),
            (col_sparkline_x, "7-Day Trend"),
            (col_anomaly_x, "⚠")
        ]
        
        for x, label in headers:
            ax.text(x, header_y, label,
                   ha='left', va='center', fontsize=9, fontweight='bold',
                   transform=ax.transAxes)
        
        # Draw header underline
        ax.plot([0.03, 0.97], [header_y - 0.02, header_y - 0.02],
               color='black', linewidth=1, transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # DATA ROWS
        # ═══════════════════════════════════════════════════════════════
        
        for i, student in enumerate(students_sorted):
            row_y = header_y - 0.05 - (i * row_height)
            
            # Extract student data
            name = student.get("name", "Unknown")
            accuracy = student.get("accuracy", 0.0)
            streak = student.get("streak", 0)
            weakest_module = student.get("weakest_module", "N/A")
            last_active = student.get("last_active", "N/A")
            sparkline = student.get("sparkline", [])
            anomaly_flag = student.get("anomaly_flag", False)
            
            # Determine row background color (highlight at-risk students)
            if accuracy < 0.60:
                # Light red background for at-risk
                rect = Rectangle((0.03, row_y - row_height * 0.4), 0.94, row_height * 0.8,
                               facecolor='#FFEBEE', edgecolor='none',
                               transform=ax.transAxes, zorder=0)
                ax.add_patch(rect)
            
            # Name (truncate if too long)
            name_display = name[:12] if len(name) > 12 else name
            ax.text(col_name_x, row_y, name_display,
                   ha='left', va='center', fontsize=8,
                   transform=ax.transAxes)
            
            # Accuracy (color-coded)
            if accuracy >= 0.75:
                acc_color = '#4CAF50'  # Green
            elif accuracy >= 0.60:
                acc_color = '#FFC107'  # Yellow
            else:
                acc_color = '#F44336'  # Red
            
            ax.text(col_accuracy_x, row_y, f"{accuracy:.0%}",
                   ha='left', va='center', fontsize=8, fontweight='bold',
                   color=acc_color, transform=ax.transAxes)
            
            # Streak
            streak_display = f"{streak}d" if streak > 0 else "-"
            streak_color = '#4CAF50' if streak >= 7 else 'black'
            ax.text(col_streak_x, row_y, streak_display,
                   ha='left', va='center', fontsize=8, color=streak_color,
                   transform=ax.transAxes)
            
            # Weakest module (truncate if too long)
            weakest_display = weakest_module.replace('_', ' ').title()
            if len(weakest_display) > 12:
                weakest_display = weakest_display[:9] + "..."
            ax.text(col_weakest_x, row_y, weakest_display,
                   ha='left', va='center', fontsize=7,
                   transform=ax.transAxes)
            
            # Last active (format date)
            last_active_display = last_active
            if len(last_active_display) > 10:
                # Try to extract just the date part (YYYY-MM-DD)
                last_active_display = last_active_display[:10]
            ax.text(col_last_active_x, row_y, last_active_display,
                   ha='left', va='center', fontsize=7,
                   transform=ax.transAxes)
            
            # ═══════════════════════════════════════════════════════════════
            # SPARKLINE (7-day accuracy trend)
            # ═══════════════════════════════════════════════════════════════
            
            if sparkline and len(sparkline) > 0:
                sparkline_width = 0.12
                sparkline_height = row_height * 0.6
                sparkline_x_start = col_sparkline_x
                sparkline_y_center = row_y
                
                # Normalize sparkline values to 0-1 range
                min_val = min(sparkline)
                max_val = max(sparkline)
                value_range = max_val - min_val if max_val > min_val else 1.0
                
                # Calculate positions for sparkline points
                num_points = len(sparkline)
                x_positions = [sparkline_x_start + (j / (num_points - 1 if num_points > 1 else 1)) * sparkline_width
                              for j in range(num_points)]
                
                y_positions = [sparkline_y_center - sparkline_height/2 + 
                              ((val - min_val) / value_range) * sparkline_height
                              for val in sparkline]
                
                # Draw sparkline
                for j in range(len(x_positions) - 1):
                    ax.plot([x_positions[j], x_positions[j+1]], 
                           [y_positions[j], y_positions[j+1]],
                           color='#2196F3', linewidth=1.5, transform=ax.transAxes)
                
                # Draw points
                for x, y in zip(x_positions, y_positions):
                    ax.plot(x, y, 'o', color='#2196F3', markersize=3,
                           transform=ax.transAxes)
            else:
                # No sparkline data
                ax.text(col_sparkline_x + 0.06, row_y, "-",
                       ha='center', va='center', fontsize=8, color='gray',
                       transform=ax.transAxes)
            
            # ═══════════════════════════════════════════════════════════════
            # ANOMALY FLAG
            # ═══════════════════════════════════════════════════════════════
            
            if anomaly_flag:
                # Red warning indicator
                ax.text(col_anomaly_x, row_y, "⚠",
                       ha='center', va='center', fontsize=10, color='#F44336',
                       transform=ax.transAxes)
            else:
                # No anomaly
                ax.text(col_anomaly_x, row_y, "✓",
                       ha='center', va='center', fontsize=8, color='#4CAF50',
                       transform=ax.transAxes)
        
        # ═══════════════════════════════════════════════════════════════
        # FOOTER: Legend and Summary
        # ═══════════════════════════════════════════════════════════════
        
        footer_y = 0.05
        
        # Color legend
        ax.text(0.05, footer_y, "Legend:",
               ha='left', va='center', fontsize=8, fontweight='bold',
               transform=ax.transAxes)
        
        legend_items = [
            (0.12, "Green = Good (≥75%)", '#4CAF50'),
            (0.28, "Yellow = OK (60-75%)", '#FFC107'),
            (0.44, "Red = Needs Help (<60%)", '#F44336'),
            (0.64, "⚠ = Anomaly Detected", '#F44336')
        ]
        
        for x, label, color in legend_items:
            ax.text(x, footer_y, label,
                   ha='left', va='center', fontsize=7, color=color,
                   transform=ax.transAxes)
        
        # Summary stats
        at_risk_count = sum(1 for s in students if s.get("accuracy", 0) < 0.60)
        anomaly_count = sum(1 for s in students if s.get("anomaly_flag", False))
        
        summary_text = f"Total: {len(students)} | At Risk: {at_risk_count} | Anomalies: {anomaly_count}"
        ax.text(0.97, footer_y, summary_text,
               ha='right', va='center', fontsize=8, fontweight='bold',
               transform=ax.transAxes)
