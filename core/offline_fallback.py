"""
Offline Fallback Utility
=========================
Handles graceful degradation when API is unavailable.
Provides local file operations for questions and session data.
"""

from typing import Dict, List
import json
import csv
import os
import random
from datetime import datetime


class OfflineFallback:
    """Handles offline fallback for API operations."""
    
    @staticmethod
    def load_local_questions(category: str, difficulty: str = "medium", count: int = 10) -> List[Dict]:
        """Load questions from local JSON files.
        
        Args:
            category: Question category (e.g., "colors", "animals")
            difficulty: Difficulty level ("easy", "medium", "hard")
            count: Number of questions to load
            
        Returns:
            List of question dictionaries (may be empty if file not found)
        """
        try:
            local_path = f"assets/questions/{category}.json"
            
            # Check if file exists
            if not os.path.exists(local_path):
                print(f"[OfflineFallback] File not found: {local_path}")
                return []
            
            # Load questions from file
            with open(local_path, 'r', encoding='utf-8') as f:
                all_questions = json.load(f)
            
            # Validate that we got a list
            if not isinstance(all_questions, list):
                print(f"[OfflineFallback] Invalid format in {local_path}")
                return []
            
            # Filter by difficulty
            filtered = [q for q in all_questions if q.get("difficulty") == difficulty]
            
            # If no questions match the difficulty, use all questions
            if len(filtered) == 0:
                print(f"[OfflineFallback] No {difficulty} questions found, using all difficulties")
                filtered = all_questions
            
            # Shuffle and select the requested count
            random.shuffle(filtered)
            selected = filtered[:min(count, len(filtered))]
            
            print(f"[OfflineFallback] Loaded {len(selected)} questions from {local_path}")
            return selected
            
        except json.JSONDecodeError as e:
            print(f"[OfflineFallback] JSON decode error in {category}.json: {e}")
            return []
        except Exception as e:
            print(f"[OfflineFallback] Error loading questions: {e}")
            return []
    
    @staticmethod
    def save_session_locally(session_data: Dict) -> None:
        """Save session to local CSV file.
        
        Args:
            session_data: Session metrics dictionary
            
        Raises:
            Exception: If save fails (caller should handle)
        """
        # Ensure logs directory exists
        os.makedirs("logs", exist_ok=True)
        
        csv_path = "logs/sessions_local.csv"
        file_exists = os.path.exists(csv_path)
        
        try:
            # Write to CSV
            with open(csv_path, 'a', newline='', encoding='utf-8') as f:
                # Get all keys from session_data
                fieldnames = list(session_data.keys())
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                # Write header if file is new
                if not file_exists:
                    writer.writeheader()
                
                writer.writerow(session_data)
            
            print(f"[OfflineFallback] Session saved to {csv_path}")
            
        except Exception as e:
            print(f"[OfflineFallback] Error saving session locally: {e}")
            raise
    
    @staticmethod
    def get_local_stats(child_id: str) -> Dict:
        """Get statistics from local CSV logs.
        
        Args:
            child_id: Child identifier
            
        Returns:
            Statistics dictionary with total_sessions, avg_accuracy, weak_areas, etc.
        """
        csv_path = "logs/sessions_local.csv"
        
        # Default stats
        stats = {
            "total_sessions": 0,
            "avg_accuracy": 0.0,
            "avg_score": 0.0,
            "modules_played": [],
            "weak_areas": [],
            "category_performance": {}
        }
        
        try:
            # Check if file exists
            if not os.path.exists(csv_path):
                print(f"[OfflineFallback] No local session data found")
                return stats
            
            # Read CSV file
            sessions = []
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Filter by child_id
                    if row.get('child_id') == child_id:
                        sessions.append(row)
            
            # Calculate statistics
            if len(sessions) > 0:
                stats["total_sessions"] = len(sessions)
                
                # Calculate averages
                accuracies = []
                scores = []
                modules = set()
                categories = {}
                
                for session in sessions:
                    # Accuracy
                    try:
                        accuracy = float(session.get('accuracy', 0))
                        accuracies.append(accuracy)
                    except (ValueError, TypeError):
                        pass
                    
                    # Score
                    try:
                        score = float(session.get('score', 0))
                        scores.append(score)
                    except (ValueError, TypeError):
                        pass
                    
                    # Modules
                    module = session.get('module')
                    if module:
                        modules.add(module)
                    
                    # Category performance
                    category = session.get('category')
                    if category:
                        if category not in categories:
                            categories[category] = []
                        try:
                            acc = float(session.get('accuracy', 0))
                            categories[category].append(acc)
                        except (ValueError, TypeError):
                            pass
                
                # Calculate averages
                if accuracies:
                    stats["avg_accuracy"] = sum(accuracies) / len(accuracies)
                
                if scores:
                    stats["avg_score"] = sum(scores) / len(scores)
                
                stats["modules_played"] = list(modules)
                
                # Calculate category performance
                for category, accs in categories.items():
                    if accs:
                        stats["category_performance"][category] = sum(accs) / len(accs)
                
                # Identify weak areas (categories with < 70% accuracy)
                weak_areas = [
                    cat for cat, acc in stats["category_performance"].items()
                    if acc < 0.7
                ]
                stats["weak_areas"] = weak_areas
            
            print(f"[OfflineFallback] Loaded stats for {child_id}: {stats['total_sessions']} sessions")
            return stats
            
        except Exception as e:
            print(f"[OfflineFallback] Error loading local stats: {e}")
            return stats
