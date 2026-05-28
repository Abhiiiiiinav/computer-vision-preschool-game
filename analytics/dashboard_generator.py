"""
Dashboard Generator — Orchestrate Generation of All Dashboard Types
====================================================================
Coordinates generation of teacher dashboard, student dashboard, and existing
dashboards (velocity, milestone, difficulty).

Ensures consistent folder structure and handles errors gracefully.
"""

import os
import sys
from typing import Dict, Optional

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.session_analytics import SessionAnalytics
from analytics.analytics_engine import AnalyticsEngine
from analytics.teacher_dashboard import TeacherDashboard
from analytics.student_dashboard import StudentDashboard

# Import existing dashboard functions
from analytics.velocity_dashboard import plot_velocity_dashboard
from analytics.milestone_map import plot_milestone_map
from analytics.difficulty_chart import plot_difficulty_history


# ═══════════════════════════════════════════════════════════════
# DASHBOARD GENERATOR
# ═══════════════════════════════════════════════════════════════

class DashboardGenerator:
    """Orchestrate generation of all dashboard types."""
    
    def __init__(self):
        """Initialize with analytics, engine, and dashboard instances."""
        self.analytics = SessionAnalytics()
        self.engine = AnalyticsEngine()
        self.teacher_dash = TeacherDashboard(self.analytics, self.engine)
        self.student_dash = StudentDashboard(self.analytics, self.engine)
    
    def generate_all_dashboards(self, child_id: str) -> Dict[str, str]:
        """Generate all dashboards for a child and return file paths.
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            Dictionary with keys: "teacher", "student", "velocity", "milestone", "difficulty"
            All values are file paths to generated PNG files
            
        Postconditions:
            - All returned paths point to existing PNG files
            - Reports folder is opened automatically
            - Errors are logged but do not crash the system
        """
        # Validate child_id is non-empty
        if not child_id or not isinstance(child_id, str):
            print(f"Error: Invalid child_id: {child_id}")
            return {}
        
        print(f"\n{'='*60}")
        print(f"Generating all dashboards for child_id: {child_id}")
        print(f"{'='*60}\n")
        
        dashboard_paths = {}
        
        # Generate teacher dashboard
        teacher_path = self.generate_teacher_dashboard(child_id)
        if teacher_path:
            dashboard_paths["teacher"] = teacher_path
        
        # Generate student dashboard
        student_path = self.generate_student_dashboard(child_id)
        if student_path:
            dashboard_paths["student"] = student_path
        
        # Generate existing dashboards
        existing_paths = self.generate_existing_dashboards(child_id)
        dashboard_paths.update(existing_paths)
        
        # Open reports folder
        self.open_reports_folder(child_id)
        
        # Summary
        print(f"\n{'='*60}")
        print(f"Dashboard generation complete!")
        print(f"Generated {len(dashboard_paths)} dashboard(s)")
        print(f"{'='*60}\n")
        
        return dashboard_paths
    
    def generate_teacher_dashboard(self, child_id: str) -> Optional[str]:
        """Generate teacher dashboard only.
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            File path to generated PNG, or None if generation failed
        """
        try:
            path = self.teacher_dash.generate(child_id)
            print(f"✓ Teacher dashboard generated: {path}")
            return path
        except Exception as e:
            print(f"✗ Failed to generate teacher dashboard: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def generate_student_dashboard(self, child_id: str) -> Optional[str]:
        """Generate student dashboard only.
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            File path to generated PNG, or None if generation failed
        """
        try:
            path = self.student_dash.generate(child_id)
            print(f"✓ Student dashboard generated: {path}")
            return path
        except Exception as e:
            print(f"✗ Failed to generate student dashboard: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def generate_existing_dashboards(self, child_id: str) -> Dict[str, str]:
        """Generate existing dashboards (velocity, milestone, difficulty).
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            Dictionary with keys: "velocity", "milestone", "difficulty"
            Values are file paths to generated PNG files
        """
        paths = {}
        
        # Generate velocity dashboard
        try:
            velocity_path = plot_velocity_dashboard(child_id)
            if velocity_path:
                paths["velocity"] = velocity_path
                print(f"✓ Velocity dashboard generated: {velocity_path}")
        except Exception as e:
            print(f"✗ Failed to generate velocity dashboard: {e}")
        
        # Generate milestone map
        try:
            milestone_path = plot_milestone_map(child_id)
            if milestone_path:
                paths["milestone"] = milestone_path
                print(f"✓ Milestone map generated: {milestone_path}")
        except Exception as e:
            print(f"✗ Failed to generate milestone map: {e}")
        
        # Generate difficulty chart
        try:
            difficulty_path = plot_difficulty_history(child_id)
            if difficulty_path:
                paths["difficulty"] = difficulty_path
                print(f"✓ Difficulty chart generated: {difficulty_path}")
        except Exception as e:
            print(f"✗ Failed to generate difficulty chart: {e}")
        
        return paths
    
    def open_reports_folder(self, child_id: str) -> None:
        """Open the student's reports folder in file explorer.
        
        Args:
            child_id: Unique identifier for the child
        """
        import re
        import platform
        import subprocess
        from core.profile_manager import ProfileManager
        
        try:
            # Get student name
            profile_manager = ProfileManager()
            student = profile_manager.get_student(child_id)
            
            if student:
                student_name = student.get("name", "Unknown")
            else:
                student_name = child_id[:8]
            
            # Sanitize student name for file path
            student_name_safe = re.sub(r'[^\w\s-]', '', student_name).strip().replace(' ', '_')
            
            # Determine reports folder path
            reports_dir = os.path.join("data", "reports", student_name_safe)
            
            # Create folder if it doesn't exist
            os.makedirs(reports_dir, exist_ok=True)
            
            # Get absolute path
            abs_path = os.path.abspath(reports_dir)
            
            # Open folder using platform-specific command
            system = platform.system()
            
            if system == "Windows":
                os.startfile(abs_path)
            elif system == "Darwin":  # macOS
                subprocess.run(["open", abs_path], check=False)
            else:  # Linux and others
                subprocess.run(["xdg-open", abs_path], check=False)
            
            print(f"✓ Opened reports folder: {abs_path}")
            
        except Exception as e:
            print(f"✗ Failed to open reports folder: {e}")
            # Don't raise - this is a nice-to-have feature
