"""
Analytics Engine — Compute Predictive Signals and Advanced Metrics
===================================================================
Computes rolling accuracy predictions, adaptive difficulty signals,
engagement dropoff rates, and class-level aggregates for teacher dashboards.

Based on research-backed predictive analytics for early childhood education.
"""

import os
import sys
from typing import Dict, List, Any, Optional, TypedDict, Tuple
from collections import defaultdict

# Add project root to path
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from analytics.session_analytics import SessionAnalytics

# Import scipy for linear regression (will be added as dependency)
try:
    from scipy import stats
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("Warning: scipy not available. Install with: pip install scipy>=1.7.0")


# ═══════════════════════════════════════════════════════════════
# DATA MODELS
# ═══════════════════════════════════════════════════════════════

class PredictiveSignals(TypedDict):
    """Predictive signals computed by AnalyticsEngine."""
    predicted_accuracy: Dict[str, Any]  # {"next_session": 0.75, "confidence": 0.85, "risk_level": "low"}
    engagement_dropoff: Dict[str, float]  # {"ball_tracking": 0.1, "empathy_training": 0.3}
    adaptive_difficulty_signal: Dict[str, str]  # {"ball_tracking": "upgrade", "reading": "maintain"}
    at_risk_flag: bool  # True if accuracy <60% in last 5 sessions
    anomaly_detected: bool  # True if accuracy drop >20% vs rolling avg


class ClassAggregates(TypedDict):
    """Aggregated metrics across multiple students."""
    avg_accuracy_per_module: Dict[str, float]  # {"ball_tracking": 0.78, "reading": 0.82}
    avg_accuracy_per_week: List[float]  # [0.75, 0.78, 0.80, 0.82]
    sessions_completed_count: int
    sessions_completed_trend: str  # "increasing", "decreasing", "stable"
    students_at_risk: List[str]  # ["child_001", "child_003"]
    avg_session_duration_vs_target: Dict[str, float]  # {"actual": 4.5, "target": 5.0}


# ═══════════════════════════════════════════════════════════════
# ANALYTICS ENGINE
# ═══════════════════════════════════════════════════════════════

class AnalyticsEngine:
    """Compute predictive signals and advanced metrics from session data."""
    
    def __init__(self, sessions_dir: Optional[str] = None):
        """Initialize with session data source.
        
        Args:
            sessions_dir: Optional path to sessions directory. 
                         Defaults to data/sessions/ if not provided.
        """
        self.session_analytics = SessionAnalytics(sessions_dir=sessions_dir)
        self.sessions_dir = sessions_dir
    
    def compute_predictive_signals(self, child_id: str) -> PredictiveSignals:
        """Compute all predictive signals for a child.
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            PredictiveSignals dictionary with all computed signals
            
        Preconditions:
            - child_id is non-empty string
            - child_id exists in session data
            
        Postconditions:
            - Returns valid PredictiveSignals dictionary
            - All accuracy predictions are between 0.0 and 1.0
            - risk_level is one of: "low", "medium", "high"
        """
        # Validate preconditions
        if not child_id or not isinstance(child_id, str):
            raise ValueError(f"child_id must be a non-empty string, got {child_id}")
        
        # Step 1: Call compute_rolling_accuracy_model()
        try:
            predicted_accuracy = self.compute_rolling_accuracy_model(child_id, window=5)
        except (ValueError, RuntimeError) as e:
            # Insufficient data or scipy not installed - return default values
            predicted_accuracy = {
                "next_session": 0.5,
                "confidence": 0.0,
                "risk_level": "unknown",
                "trend": "unknown"
            }
        
        # Step 2: Call compute_engagement_dropoff()
        engagement_dropoff = self.compute_engagement_dropoff(child_id)
        
        # Step 3: Call compute_adaptive_difficulty_signal()
        adaptive_difficulty_signal = self.compute_adaptive_difficulty_signal(child_id, window=3)
        
        # Step 4: Compute at_risk_flag (accuracy <60% in last 5 sessions)
        at_risk_flag = False
        try:
            sessions = self.session_analytics.logger.get_sessions(child_id=child_id)
            
            # Get last 5 sessions with accuracy data
            # Get last 5 sessions with accuracy data
            recent_accuracies = []
            for session in sessions:
                acc_pct = self.session_analytics._extract_accuracy_pct(session)
                
                # Skip sessions without accuracy
                if acc_pct is None:
                    continue
                
                accuracy = acc_pct / 100.0
                
                # Validate accuracy bounds
                if 0.0 <= accuracy <= 1.0:
                    recent_accuracies.append(accuracy)
                
                # Stop once we have 5 sessions
                if len(recent_accuracies) >= 5:
                    break
            
            # Check if we have at least 5 sessions
            if len(recent_accuracies) >= 5:
                avg_accuracy = sum(recent_accuracies) / len(recent_accuracies)
                at_risk_flag = avg_accuracy < 0.6
        except Exception as e:
            # If any error occurs, default to False
            at_risk_flag = False
        
        # Step 5: Compute anomaly_detected (accuracy drop >20% vs rolling avg)
        anomaly_detected = False
        try:
            sessions = self.session_analytics.logger.get_sessions(child_id=child_id)
            
            # Get accuracy values from recent sessions
            accuracies = []
            for session in sessions:
                acc_pct = self.session_analytics._extract_accuracy_pct(session)
                
                # Skip sessions without accuracy
                if acc_pct is None:
                    continue
                
                accuracy = acc_pct / 100.0
                
                # Validate accuracy bounds
                if 0.0 <= accuracy <= 1.0:
                    accuracies.append(accuracy)
                
                # We need at least 6 sessions (5 for rolling avg + 1 current)
                if len(accuracies) >= 6:
                    break
            
            # Check if we have enough data
            if len(accuracies) >= 6:
                # Current accuracy is the most recent (first in list)
                current_accuracy = accuracies[0]
                
                # Rolling average is the average of the next 5 sessions
                rolling_avg = sum(accuracies[1:6]) / 5
                
                # Check if current accuracy drops more than 20% below rolling avg
                # Drop > 20% means: current < rolling_avg - 0.20
                if current_accuracy < (rolling_avg - 0.20):
                    anomaly_detected = True
        except Exception as e:
            # If any error occurs, default to False
            anomaly_detected = False
        
        # Step 6: Build and return PredictiveSignals dictionary
        signals: PredictiveSignals = {
            "predicted_accuracy": predicted_accuracy,
            "engagement_dropoff": engagement_dropoff,
            "adaptive_difficulty_signal": adaptive_difficulty_signal,
            "at_risk_flag": at_risk_flag,
            "anomaly_detected": anomaly_detected
        }
        
        # Validate postconditions
        assert isinstance(signals["predicted_accuracy"], dict), "predicted_accuracy must be a dictionary"
        assert isinstance(signals["engagement_dropoff"], dict), "engagement_dropoff must be a dictionary"
        assert isinstance(signals["adaptive_difficulty_signal"], dict), "adaptive_difficulty_signal must be a dictionary"
        assert isinstance(signals["at_risk_flag"], bool), "at_risk_flag must be a boolean"
        assert isinstance(signals["anomaly_detected"], bool), "anomaly_detected must be a boolean"
        
        return signals
    
    def compute_rolling_accuracy_model(self, child_id: str, window: int = 5) -> Dict[str, Any]:
        """Predict next session accuracy using rolling N-session model.
        
        Uses linear regression on the last N sessions to predict the next session's
        accuracy. Includes confidence score (R²) and risk level assessment.
        
        Args:
            child_id: Unique identifier for the child
            window: Number of recent sessions to use (default: 5)
            
        Returns:
            Dictionary with:
                - next_session: Predicted accuracy (0.0-1.0)
                - confidence: R² score (0.0-1.0)
                - risk_level: "low", "medium", or "high"
                - trend: "improving" or "declining"
                
        Preconditions:
            - child_id has at least `window` sessions logged
            - All session accuracy values are between 0.0 and 1.0
            - window is a positive integer
            
        Postconditions:
            - predicted_accuracy is clamped between 0.0 and 1.0
            - risk_level is one of: "low", "medium", "high"
            - confidence is between 0.0 and 1.0
        """
        # Validate preconditions
        if not isinstance(window, int) or window <= 0:
            raise ValueError(f"window must be a positive integer, got {window}")
        
        if not SCIPY_AVAILABLE:
            raise RuntimeError("scipy is required for compute_rolling_accuracy_model(). Install with: pip install scipy>=1.7.0")
        
        # Step 1: Load recent sessions
        sessions = self.session_analytics.logger.get_sessions(child_id=child_id)
        
        if len(sessions) < window:
            raise ValueError(
                f"Insufficient data: child_id '{child_id}' has {len(sessions)} sessions, "
                f"but window={window} requires at least {window} sessions"
            )
        
        # Step 2: Extract accuracy values from last N sessions
        # Sessions are sorted newest first, so we iterate and collect valid sessions
        recent_accuracies = []
        
        for session in sessions:
            acc_pct = self.session_analytics._extract_accuracy_pct(session)
            
            # Skip sessions without accuracy field
            if acc_pct is None:
                continue
            
            accuracy = acc_pct / 100.0
            
            # Validate accuracy bounds
            if not (0.0 <= accuracy <= 1.0):
                raise ValueError(
                    f"Session {session.get('session_id')} has invalid accuracy {accuracy}. "
                    f"Must be between 0.0 and 1.0"
                )
            
            recent_accuracies.append(accuracy)
            
            # Stop once we have enough sessions
            if len(recent_accuracies) >= window:
                break
        
        # Check if we have enough valid sessions
        if len(recent_accuracies) < window:
            raise ValueError(
                f"Insufficient data: child_id '{child_id}' has only {len(recent_accuracies)} sessions with accuracy data, "
                f"but window={window} requires at least {window} sessions"
            )
        
        # Reverse to get chronological order (oldest to newest)
        recent_accuracies = list(reversed(recent_accuracies))
        
        # Step 3: Compute linear regression
        x = list(range(window))  # [0, 1, 2, ..., window-1]
        y = recent_accuracies
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
        
        # Step 4: Predict next session accuracy
        next_x = window
        predicted_accuracy = slope * next_x + intercept
        
        # Clamp to valid range [0.0, 1.0]
        predicted_accuracy = max(0.0, min(1.0, predicted_accuracy))
        
        # Step 5: Calculate confidence (R² score)
        confidence = r_value ** 2
        confidence = max(0.0, min(1.0, confidence))  # Ensure valid range
        
        # Step 6: Determine risk level
        if predicted_accuracy < 0.6:
            risk_level = "high"
        elif predicted_accuracy < 0.75:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Determine trend
        trend = "improving" if slope > 0 else "declining"
        
        # Build prediction dictionary
        prediction = {
            "next_session": round(predicted_accuracy, 4),
            "confidence": round(confidence, 4),
            "risk_level": risk_level,
            "trend": trend
        }
        
        # Validate postconditions
        assert 0.0 <= prediction["next_session"] <= 1.0, "Predicted accuracy out of bounds"
        assert prediction["risk_level"] in ["low", "medium", "high"], "Invalid risk level"
        assert 0.0 <= prediction["confidence"] <= 1.0, "Confidence out of bounds"
        
        return prediction
    
    def compute_engagement_dropoff(self, child_id: str) -> Dict[str, float]:
        """Calculate sessions started vs completed per module.
        
        Computes the dropoff rate (1 - completed/started) for each module
        to identify engagement issues.
        
        Args:
            child_id: Unique identifier for the child
            
        Returns:
            Dictionary mapping module names to dropoff rates (0.0-1.0)
            Example: {"ball_tracking": 0.1, "empathy_training": 0.3}
            
        Postconditions:
            - All dropoff values are between 0.0 and 1.0
        """
        # Step 1: Load all sessions for this child
        sessions = self.session_analytics.logger.get_sessions(child_id=child_id)
        
        # Step 2: Group sessions by module and count started vs completed
        sessions_by_module = defaultdict(lambda: {"started": 0, "completed": 0})
        
        for session in sessions:
            module_name = session.get("module_name")
            if not module_name:
                continue
            
            # Count as started
            sessions_by_module[module_name]["started"] += 1
            
            # Determine if session was completed
            # A session is considered completed if it has meaningful progress:
            # - Has rounds_played > 0, OR
            # - Has levels_completed > 0, OR
            # - Has duration > 10 seconds AND has accuracy data, OR
            # - Has words_completed > 0, OR
            # - Has objects_sorted > 0
            
            is_completed = False
            
            # Check metrics for completion indicators
            metrics = session.get("metrics", {})
            
            # Check various completion indicators
            if metrics.get("rounds_played", 0) > 0:
                is_completed = True
            elif metrics.get("rounds_completed", 0) > 0:
                is_completed = True
            elif metrics.get("levels_completed", 0) > 0:
                is_completed = True
            elif metrics.get("words_completed", 0) > 0:
                is_completed = True
            elif metrics.get("objects_sorted", 0) > 0:
                is_completed = True
            elif metrics.get("pairs_found", 0) > 0:
                is_completed = True
            elif session.get("duration_seconds", 0) > 10 and "accuracy" in metrics:
                is_completed = True
            elif session.get("duration_seconds", 0) > 10 and "accuracy" in session:
                is_completed = True
            
            if is_completed:
                sessions_by_module[module_name]["completed"] += 1
        
        # Step 3: Calculate dropoff rate per module
        dropoff_rates = {}
        
        for module_name, counts in sessions_by_module.items():
            started = counts["started"]
            completed = counts["completed"]
            
            if started == 0:
                # No sessions for this module
                dropoff_rate = 0.0
            else:
                # dropoff_rate = 1 - (completed / started)
                dropoff_rate = 1.0 - (completed / started)
            
            # Ensure valid range [0.0, 1.0]
            dropoff_rate = max(0.0, min(1.0, dropoff_rate))
            
            dropoff_rates[module_name] = round(dropoff_rate, 4)
        
        # Validate postcondition
        for module, rate in dropoff_rates.items():
            assert 0.0 <= rate <= 1.0, f"Dropoff rate for {module} out of bounds: {rate}"
        
        return dropoff_rates
    
    def compute_adaptive_difficulty_signal(self, child_id: str, window: int = 3) -> Dict[str, str]:
        """Determine if difficulty should be adjusted based on N-session window.
        
        Analyzes recent performance per module to suggest difficulty adjustments:
        - "upgrade": High accuracy (>=85%) with low variance (<0.1)
        - "downgrade": Low accuracy (<60%) or high variance (>0.2)
        - "maintain": Appropriate difficulty level
        
        Args:
            child_id: Unique identifier for the child
            window: Number of recent sessions to analyze per module (default: 3)
            
        Returns:
            Dictionary mapping module names to signals
            Example: {"ball_tracking": "upgrade", "reading": "maintain"}
            
        Preconditions:
            - child_id has sessions logged
            - window is a positive integer
            
        Postconditions:
            - All signal values are one of: "upgrade", "downgrade", "maintain"
            - Modules with insufficient data default to "maintain"
        """
        # Validate preconditions
        if not isinstance(window, int) or window <= 0:
            raise ValueError(f"window must be a positive integer, got {window}")
        
        # Step 1: Load all sessions for this child
        sessions = self.session_analytics.logger.get_sessions(child_id=child_id)
        
        # Step 2: Group sessions by module
        sessions_by_module = defaultdict(list)
        for session in sessions:
            module_name = session.get("module_name")
            if module_name:
                sessions_by_module[module_name].append(session)
        
        signals = {}
        
        # Step 3: Process each module
        for module_name, module_sessions in sessions_by_module.items():
            # Check if we have enough data
            if len(module_sessions) < window:
                signals[module_name] = "maintain"  # Not enough data
                continue
            
            # Step 4: Get last N sessions for this module (already sorted newest first)
            recent_sessions = module_sessions[:window]
            
            # Step 5: Extract accuracy values
            accuracies = []
            for session in recent_sessions:
                acc_pct = self.session_analytics._extract_accuracy_pct(session)
                
                # Skip sessions without accuracy
                if acc_pct is None:
                    continue
                
                accuracy = acc_pct / 100.0
                
                # Validate accuracy bounds
                if not (0.0 <= accuracy <= 1.0):
                    continue
                
                accuracies.append(accuracy)
            
            # Check if we have enough valid accuracy values
            if len(accuracies) < window:
                signals[module_name] = "maintain"  # Not enough valid data
                continue
            
            # Step 6: Calculate average accuracy
            avg_accuracy = sum(accuracies) / len(accuracies)
            
            # Step 7: Calculate standard deviation
            mean = avg_accuracy
            variance = sum((x - mean) ** 2 for x in accuracies) / len(accuracies)
            std_dev = variance ** 0.5
            
            # Step 8: Determine signal based on thresholds
            if avg_accuracy >= 0.85 and std_dev < 0.1:
                signal = "upgrade"  # Consistently high performance
            elif avg_accuracy < 0.6 or std_dev > 0.2:
                signal = "downgrade"  # Struggling or inconsistent
            else:
                signal = "maintain"  # Appropriate difficulty
            
            signals[module_name] = signal
            
            # Validate postcondition
            assert signal in ["upgrade", "downgrade", "maintain"], f"Invalid signal: {signal}"
        
        return signals
    
    def compute_class_aggregates(self, child_ids: List[str]) -> ClassAggregates:
        """Aggregate metrics across multiple students for teacher dashboard.
        
        Computes class-level statistics including:
        - Average accuracy per module across all students
        - Weekly accuracy trends (last 4 weeks)
        - Session completion counts and trends
        - List of at-risk students (accuracy <60%)
        - Average session duration vs target
        
        Args:
            child_ids: List of child identifiers to aggregate
            
        Returns:
            ClassAggregates dictionary with all computed metrics
            
        Postconditions:
            - All accuracy values are between 0.0 and 1.0
            - sessions_completed_trend is one of: "increasing", "decreasing", "stable"
        """
        import datetime
        from collections import defaultdict
        
        # Step 1: Initialize aggregation structures
        module_accuracies = defaultdict(list)  # module -> list of accuracy values
        weekly_accuracies = [[] for _ in range(4)]  # 4 weeks of accuracy lists
        sessions_by_week = [0, 0, 0, 0]  # Count of sessions per week
        total_sessions = 0
        students_at_risk_list = []
        module_durations = defaultdict(list)  # module -> list of durations
        
        # Get current date for week calculations
        now = datetime.datetime.now()
        
        # Step 2: Iterate through all child_ids
        for child_id in child_ids:
            try:
                # Load sessions for this child
                sessions = self.session_analytics.logger.get_sessions(child_id=child_id)
                
                # Step 3: Check if this student is at-risk
                # Use last 5 sessions to determine at-risk status
                recent_accuracies = []
                for session in sessions:
                    acc_pct = self.session_analytics._extract_accuracy_pct(session)
                    
                    if acc_pct is None:
                        continue
                    
                    accuracy = acc_pct / 100.0
                    
                    # Validate accuracy bounds
                    if 0.0 <= accuracy <= 1.0:
                        recent_accuracies.append(accuracy)
                    
                    if len(recent_accuracies) >= 5:
                        break
                
                # Check if student is at-risk (avg accuracy <60% in last 5 sessions)
                if len(recent_accuracies) >= 5:
                    avg_accuracy = sum(recent_accuracies) / len(recent_accuracies)
                    if avg_accuracy < 0.6:
                        students_at_risk_list.append(child_id)
                
                # Step 4: Process all sessions for this child
                for session in sessions:
                    module_name = session.get("module_name")
                    
                    # Extract accuracy
                    acc_pct = self.session_analytics._extract_accuracy_pct(session)
                    
                    if acc_pct is not None:
                        accuracy = acc_pct / 100.0
                        # Validate accuracy bounds
                        if 0.0 <= accuracy <= 1.0:
                            # Add to module accuracies
                            if module_name:
                                module_accuracies[module_name].append(accuracy)
                            
                            # Determine which week this session belongs to
                            session_date_str = session.get("date")
                            if session_date_str:
                                try:
                                    # Parse date (format: "2025-03-02T00:00:00" or similar)
                                    session_date = datetime.datetime.fromisoformat(session_date_str.replace('Z', '+00:00'))
                                    
                                    # Calculate days ago
                                    days_ago = (now - session_date).days
                                    
                                    # Assign to week (0 = current week, 1 = last week, etc.)
                                    week_index = min(days_ago // 7, 3)  # Cap at 3 (4 weeks total)
                                    
                                    if 0 <= week_index < 4:
                                        weekly_accuracies[week_index].append(accuracy)
                                        sessions_by_week[week_index] += 1
                                except (ValueError, AttributeError):
                                    # If date parsing fails, skip this session for weekly stats
                                    pass
                    
                    # Extract duration
                    duration = session.get("duration_seconds")
                    if duration is None and "metrics" in session:
                        duration = session["metrics"].get("duration_seconds")
                    
                    if duration is not None and duration > 0 and module_name:
                        module_durations[module_name].append(duration)
                    
                    # Count total sessions
                    total_sessions += 1
                    
            except Exception as e:
                # If any error occurs for a child, log and continue with others
                print(f"Warning: Error processing child_id '{child_id}': {e}")
                continue
        
        # Step 5: Compute avg_accuracy_per_module
        avg_accuracy_per_module = {}
        for module_name, accuracies in module_accuracies.items():
            if accuracies:
                avg_acc = sum(accuracies) / len(accuracies)
                # Ensure bounds [0.0, 1.0]
                avg_acc = max(0.0, min(1.0, avg_acc))
                avg_accuracy_per_module[module_name] = round(avg_acc, 4)
        
        # Step 6: Compute avg_accuracy_per_week (last 4 weeks, oldest to newest)
        avg_accuracy_per_week = []
        for week_accuracies in reversed(weekly_accuracies):  # Reverse to get oldest first
            if week_accuracies:
                avg_acc = sum(week_accuracies) / len(week_accuracies)
                # Ensure bounds [0.0, 1.0]
                avg_acc = max(0.0, min(1.0, avg_acc))
                avg_accuracy_per_week.append(round(avg_acc, 4))
            else:
                # No data for this week
                avg_accuracy_per_week.append(0.0)
        
        # Step 7: Calculate sessions_completed_count
        sessions_completed_count = total_sessions
        
        # Step 8: Determine sessions_completed_trend
        # Compare sessions in recent weeks to determine trend
        # Reverse sessions_by_week to get oldest to newest
        sessions_by_week_ordered = list(reversed(sessions_by_week))
        
        # Calculate trend based on linear regression or simple comparison
        # Simple approach: compare first half vs second half
        if sum(sessions_by_week_ordered) == 0:
            sessions_completed_trend = "stable"
        else:
            # Compare weeks 0-1 (older) vs weeks 2-3 (newer)
            older_weeks = sessions_by_week_ordered[0] + sessions_by_week_ordered[1]
            newer_weeks = sessions_by_week_ordered[2] + sessions_by_week_ordered[3]
            
            # Calculate percentage difference
            if older_weeks == 0:
                if newer_weeks > 0:
                    sessions_completed_trend = "increasing"
                else:
                    sessions_completed_trend = "stable"
            else:
                change_ratio = (newer_weeks - older_weeks) / older_weeks
                
                # Threshold: >10% change is considered a trend
                if change_ratio > 0.1:
                    sessions_completed_trend = "increasing"
                elif change_ratio < -0.1:
                    sessions_completed_trend = "decreasing"
                else:
                    sessions_completed_trend = "stable"
        
        # Step 9: Compute avg_session_duration_vs_target
        # Calculate actual average duration across all modules
        all_durations = []
        for durations in module_durations.values():
            all_durations.extend(durations)
        
        if all_durations:
            actual_avg_duration = sum(all_durations) / len(all_durations)
        else:
            actual_avg_duration = 0.0
        
        # Target duration (assumed to be 5 minutes = 300 seconds based on design doc)
        target_duration = 300.0
        
        avg_session_duration_vs_target = {
            "actual": round(actual_avg_duration, 2),
            "target": target_duration
        }
        
        # Step 10: Build and return ClassAggregates dictionary
        aggregates: ClassAggregates = {
            "avg_accuracy_per_module": avg_accuracy_per_module,
            "avg_accuracy_per_week": avg_accuracy_per_week,
            "sessions_completed_count": sessions_completed_count,
            "sessions_completed_trend": sessions_completed_trend,
            "students_at_risk": students_at_risk_list,
            "avg_session_duration_vs_target": avg_session_duration_vs_target
        }
        
        # Validate postconditions
        for module, acc in aggregates["avg_accuracy_per_module"].items():
            assert 0.0 <= acc <= 1.0, f"Module {module} accuracy out of bounds: {acc}"
        
        for week_acc in aggregates["avg_accuracy_per_week"]:
            assert 0.0 <= week_acc <= 1.0, f"Weekly accuracy out of bounds: {week_acc}"
        
        assert aggregates["sessions_completed_trend"] in ["increasing", "decreasing", "stable"], \
            f"Invalid trend: {aggregates['sessions_completed_trend']}"
        
        return aggregates


# ═══════════════════════════════════════════════════════════════
# CLI USAGE
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import json
    
    if len(sys.argv) < 2:
        print("Usage: python analytics_engine.py <child_id>")
        sys.exit(1)
    
    child_id = sys.argv[1]
    engine = AnalyticsEngine()
    
    print(f"Analytics Engine for child: {child_id}")
    print("=" * 60)
    
    try:
        signals = engine.compute_predictive_signals(child_id)
        print(json.dumps(signals, indent=2))
    except NotImplementedError as e:
        print(f"Not yet implemented: {e}")
