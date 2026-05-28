"""
Session Analytics — Extract Insights from Enhanced Session Data
================================================================
Analyzes session logs with module_extras to generate the 20 key metrics
for teacher dashboards.

Based on research-backed metrics for early childhood education.
"""

import os
import sys
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict


def _safe_parse_date(date_str):
    """Safely parse an ISO date string, returning None on failure."""
    if not date_str or not isinstance(date_str, str):
        return None
    try:
        return datetime.fromisoformat(date_str)
    except (ValueError, TypeError):
        return None

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from core.session_logger import SessionLogger


class SessionAnalytics:
    """Analyzes session data to generate insights for dashboards."""
    
    def __init__(self, sessions_dir: Optional[str] = None):
        """Initialize analytics with session data source."""
        self.logger = SessionLogger(sessions_dir=sessions_dir)
    
    @staticmethod
    def _extract_accuracy_pct(session: dict) -> Optional[float]:
        """Extract accuracy from a session as a percentage (0-100).
        
        Handles:
          - Top-level 'accuracy' field (decimal 0.0-1.0 or percentage 0-100)
          - 'metrics.accuracy' (percentage 0-100 or decimal)
          - 'module_extras.accuracy' (percentage 0-100 or decimal)
          - 'module_extras.metrics.accuracy' (nested)
        
        Returns percentage float (0.0 to 100.0), or None if not found in any known format.
        """
        if not isinstance(session, dict):
            return None

        candidates = []
        
        # 1. Check module_extras
        extras = session.get("module_extras", {})
        if isinstance(extras, dict):
            if "accuracy" in extras and extras["accuracy"] is not None:
                candidates.append(extras["accuracy"])
            nested_metrics = extras.get("metrics", {})
            if isinstance(nested_metrics, dict) and "accuracy" in nested_metrics and nested_metrics["accuracy"] is not None:
                candidates.append(nested_metrics["accuracy"])
                
        # 2. Check metrics dict
        metrics = session.get("metrics", {})
        if isinstance(metrics, dict) and "accuracy" in metrics and metrics["accuracy"] is not None:
            candidates.append(metrics["accuracy"])
            
        # 3. Check top-level 'accuracy'
        if "accuracy" in session and session["accuracy"] is not None:
            candidates.append(session["accuracy"])

        # Try to find a non-zero candidate first
        for raw_acc in candidates:
            try:
                acc = float(raw_acc)
                if acc != 0.0:
                    if 0.0 < acc <= 1.0:
                        return acc * 100.0
                    return min(acc, 100.0)
            except (ValueError, TypeError):
                continue
                
        # Fallback to zero if all candidates were zero
        for raw_acc in candidates:
            try:
                acc = float(raw_acc)
                if acc == 0.0:
                    return 0.0
            except (ValueError, TypeError):
                continue

        return None
    
    # ═══════════════════════════════════════════════════════════════
    # TIER 1: ENGAGEMENT METRICS
    # ═══════════════════════════════════════════════════════════════
    
    def get_engagement_metrics(self, child_id: str) -> Dict[str, Any]:
        """Get engagement metrics for a child.
        
        Returns:
            - total_sessions: Total number of sessions
            - avg_session_duration_minutes: Average session length
            - sessions_this_week: Sessions in last 7 days
            - module_selection_frequency: Which modules are played most
            - xp_earned_trend: XP earned over time (if tracked)
        """
        sessions = self.logger.get_sessions(child_id=child_id)
        
        if not sessions:
            return {
                "total_sessions": 0,
                "avg_session_duration_minutes": 0.0,
                "sessions_this_week": 0,
                "module_selection_frequency": {},
                "xp_earned_trend": [],
            }
        
        # Total sessions
        total_sessions = len(sessions)
        
        # Average duration
        total_duration = sum(s.get("duration_seconds", 0) for s in sessions)
        avg_duration_minutes = (total_duration / total_sessions) / 60 if total_sessions > 0 else 0
        
        # Sessions this week
        week_ago = datetime.now() - timedelta(days=7)
        sessions_this_week = 0
        for s in sessions:
            dt = _safe_parse_date(s.get("date", ""))
            if dt and dt > week_ago:
                sessions_this_week += 1
        
        # Module selection frequency
        module_counts = defaultdict(int)
        for s in sessions:
            module_counts[s.get("module_name", "unknown")] += 1
        
        return {
            "total_sessions": total_sessions,
            "avg_session_duration_minutes": round(avg_duration_minutes, 2),
            "sessions_this_week": sessions_this_week,
            "module_selection_frequency": dict(module_counts),
            "xp_earned_trend": [],  # TODO: Calculate from score data
        }
    
    # ═══════════════════════════════════════════════════════════════
    # TIER 2: ACCURACY METRICS
    # ═══════════════════════════════════════════════════════════════
    
    def get_accuracy_metrics(self, child_id: str) -> Dict[str, Any]:
        """Get accuracy metrics for a child.
        
        Returns:
            - overall_accuracy_pct: Overall accuracy across all modules
            - per_module_accuracy: Accuracy breakdown by module
            - streak_max: Highest streak achieved
            - difficulty_level_distribution: Time spent at each difficulty
        """
        sessions = self.logger.get_sessions(child_id=child_id)
        
        if not sessions:
            return {
                "overall_accuracy_pct": 0.0,
                "per_module_accuracy": {},
                "streak_max": 0,
                "difficulty_level_distribution": {},
            }
        
        # Overall accuracy
        accuracies = []
        for s in sessions:
            acc = self._extract_accuracy_pct(s)
            if acc is not None:
                accuracies.append(acc)
        
        overall_accuracy = (sum(accuracies) / len(accuracies)) if accuracies else 0.0
        
        # Per-module accuracy
        module_accuracies = defaultdict(list)
        for s in sessions:
            acc = self._extract_accuracy_pct(s)
            if acc is not None:
                module_accuracies[s.get("module_name", "unknown")].append(acc)
        
        per_module = {
            module: (sum(accs) / len(accs))
            for module, accs in module_accuracies.items()
        }
        
        # Max streak (from module_extras)
        max_streak = 0
        for s in sessions:
            extras = s.get("module_extras", {})
            streak = extras.get("streak_max", 0)
            max_streak = max(max_streak, streak)
        
        # Difficulty distribution
        difficulty_counts = defaultdict(int)
        for s in sessions:
            extras = s.get("module_extras", {})
            difficulty = extras.get("difficulty_level", "UNKNOWN")
            difficulty_counts[difficulty] += 1
        
        return {
            "overall_accuracy_pct": round(overall_accuracy, 2),
            "per_module_accuracy": {k: round(v, 2) for k, v in per_module.items()},
            "streak_max": max_streak,
            "difficulty_level_distribution": dict(difficulty_counts),
        }
    
    # ═══════════════════════════════════════════════════════════════
    # TIER 3: SPEED METRICS
    # ═══════════════════════════════════════════════════════════════
    
    def get_speed_metrics(self, child_id: str) -> Dict[str, Any]:
        """Get speed/thinking metrics for a child.
        
        Returns:
            - avg_time_per_question_seconds: Average time per question
            - fast_wrong_rate: % of questions answered quickly AND wrong
            - slow_correct_rate: % of questions answered slowly AND correct
        """
        sessions = self.logger.get_sessions(child_id=child_id)
        
        if not sessions:
            return {
                "avg_time_per_question_seconds": 0.0,
                "fast_wrong_rate": 0.0,
                "slow_correct_rate": 0.0,
            }
        
        # Calculate from question_attempts if available
        all_attempts = []
        for s in sessions:
            attempts = s.get("question_attempts", [])
            all_attempts.extend(attempts)
        
        if not all_attempts:
            # Fallback: estimate from session duration and rounds
            total_time = sum(s.get("duration_seconds", 0) for s in sessions)
            total_rounds = sum(s.get("rounds_played", 0) for s in sessions)
            avg_time = total_time / total_rounds if total_rounds > 0 else 0
            
            return {
                "avg_time_per_question_seconds": round(avg_time, 2),
                "fast_wrong_rate": 0.0,
                "slow_correct_rate": 0.0,
            }
        
        # Analyze individual attempts
        times = [a.get("time_taken_ms", 0) / 1000 for a in all_attempts]
        avg_time = sum(times) / len(times) if times else 0
        
        fast_wrong = sum(
            1 for a in all_attempts
            if a.get("time_taken_ms", 0) < 2000 and not a.get("is_correct", False)
        )
        slow_correct = sum(
            1 for a in all_attempts
            if a.get("time_taken_ms", 0) > 5000 and a.get("is_correct", False)
        )
        
        return {
            "avg_time_per_question_seconds": round(avg_time, 2),
            "fast_wrong_rate": round((fast_wrong / len(all_attempts)) * 100, 2),
            "slow_correct_rate": round((slow_correct / len(all_attempts)) * 100, 2),
        }
    
    # ═══════════════════════════════════════════════════════════════
    # TIER 4: PATTERN METRICS (UNIQUE TO THIS APP)
    # ═══════════════════════════════════════════════════════════════
    
    def get_pattern_metrics(self, child_id: str) -> Dict[str, Any]:
        """Get pattern/struggle metrics for a child.
        
        Returns:
            - weakest_module: Module with lowest accuracy
            - emotion_confusion_matrix: Empathy Training confusion patterns
            - clue_dependency_score: Who's That scaffolding needs
            - wrong_category_pattern: Grab & Sort error patterns
            - improvement_velocity: Accuracy change over time
        """
        sessions = self.logger.get_sessions(child_id=child_id)
        
        if not sessions:
            return {
                "weakest_module": None,
                "emotion_confusion_matrix": {},
                "clue_dependency_score": 0.0,
                "wrong_category_pattern": {},
                "improvement_velocity": 0.0,
            }
        
        # Weakest module
        module_accuracies = defaultdict(list)
        for s in sessions:
            acc = self._extract_accuracy_pct(s)
            if acc is not None:
                module_accuracies[s.get("module_name", "unknown")].append(acc)
        
        weakest_module = None
        if module_accuracies:
            avg_by_module = {
                module: sum(accs) / len(accs)
                for module, accs in module_accuracies.items()
            }
            weakest_module = min(avg_by_module, key=avg_by_module.get)
        
        # Emotion confusion matrix (Empathy Training)
        emotion_confusion = defaultdict(lambda: defaultdict(int))
        empathy_sessions = [s for s in sessions if s.get("module_name") == "empathy_training"]
        for s in empathy_sessions:
            extras = s.get("module_extras", {})
            attempts = extras.get("emotion_attempts", [])
            for attempt in attempts:
                shown = attempt.get("shown", "")
                chosen = attempt.get("chosen", "")
                if shown and chosen and shown != chosen:
                    emotion_confusion[shown][chosen] += 1
        
        # Clue dependency score (Who's That)
        whos_that_sessions = [s for s in sessions if s.get("module_name") == "whos_that"]
        clue_scores = [
            s.get("module_extras", {}).get("clue_dependency_score", 0)
            for s in whos_that_sessions
        ]
        avg_clue_dependency = sum(clue_scores) / len(clue_scores) if clue_scores else 0
        
        # Wrong category pattern (Grab & Sort)
        wrong_categories = defaultdict(int)
        grab_sort_sessions = [s for s in sessions if s.get("module_name") == "grab_sort"]
        for s in grab_sort_sessions:
            extras = s.get("module_extras", {})
            wrong_detail = extras.get("wrong_bin_detail", {})
            for error, count in wrong_detail.items():
                wrong_categories[error] += count
        
        # Improvement velocity (last week vs previous week)
        two_weeks_ago = datetime.now() - timedelta(days=14)
        one_week_ago = datetime.now() - timedelta(days=7)
        
        last_week_sessions = []
        prev_week_sessions = []
        for s in sessions:
            dt = _safe_parse_date(s.get("date", ""))
            if dt is None:
                continue
            if dt > one_week_ago:
                last_week_sessions.append(s)
            elif dt > two_weeks_ago:
                prev_week_sessions.append(s)
        
        last_week_accs = [self._extract_accuracy_pct(s) for s in last_week_sessions]
        last_week_accs = [a / 100.0 for a in last_week_accs if a is not None]
        last_week_acc = (sum(last_week_accs) / len(last_week_accs)) if last_week_accs else 0.0
        
        prev_week_accs = [self._extract_accuracy_pct(s) for s in prev_week_sessions]
        prev_week_accs = [a / 100.0 for a in prev_week_accs if a is not None]
        prev_week_acc = (sum(prev_week_accs) / len(prev_week_accs)) if prev_week_accs else 0.0
        improvement = (last_week_acc - prev_week_acc) * 100
        
        return {
            "weakest_module": weakest_module,
            "emotion_confusion_matrix": {k: dict(v) for k, v in emotion_confusion.items()},
            "clue_dependency_score": round(avg_clue_dependency, 2),
            "wrong_category_pattern": dict(wrong_categories),
            "improvement_velocity": round(improvement, 2),
        }
    
    # ═══════════════════════════════════════════════════════════════
    # COMPLETE DASHBOARD DATA
    # ═══════════════════════════════════════════════════════════════
    
    def get_complete_dashboard_data(self, child_id: str) -> Dict[str, Any]:
        """Get all metrics for a child's dashboard.
        
        Returns complete data structure with all 4 tiers of metrics.
        """
        return {
            "child_id": child_id,
            "engagement": self.get_engagement_metrics(child_id),
            "accuracy": self.get_accuracy_metrics(child_id),
            "speed": self.get_speed_metrics(child_id),
            "pattern": self.get_pattern_metrics(child_id),
        }


# ═══════════════════════════════════════════════════════════════
# CLI USAGE
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python session_analytics.py <child_id>")
        sys.exit(1)
    
    child_id = sys.argv[1]
    analytics = SessionAnalytics()
    data = analytics.get_complete_dashboard_data(child_id)
    
    print(json.dumps(data, indent=2))
