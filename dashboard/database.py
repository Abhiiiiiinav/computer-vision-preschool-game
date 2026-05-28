"""
Database Module -- MySQL Backend for Session Storage
=======================================================
Uses mysql-connector-python to store session data with the schema:

    sessions table:
      session_id   VARCHAR(64)  PRIMARY KEY
      module_id    VARCHAR(64)  NOT NULL
      player_id    VARCHAR(64)  NOT NULL
      score        FLOAT        DEFAULT 0
      max_streak   INT          DEFAULT 0
      accuracy     FLOAT        DEFAULT 0   (percentage 0-100)
      speed        FLOAT        DEFAULT 0   (avg seconds per round)
      played_at    DATETIME
      duration     FLOAT        DEFAULT 0   (total seconds)
      rounds       INT          DEFAULT 0

Usage:
    from dashboard.database import SessionDB
    db = SessionDB()
    db.insert_session(session_id, module_id, player_id, ...)
    rows = db.get_sessions(player_id="909be94e")
"""

import os
import sys
import json
import glob
from datetime import datetime
from typing import Optional, List, Dict, Any

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False
    print("[Database] WARNING: mysql-connector-python not installed. pip install mysql-connector-python")

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ===================================================================
# MYSQL CONFIG
# ===================================================================

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "Abhinav#2211",
    "database": "smart_learning",
    "connection_timeout": 3,  # Fail fast if MySQL server isn't running
}

CREATE_DB_SQL = "CREATE DATABASE IF NOT EXISTS smart_learning"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS sessions (
    session_id   VARCHAR(64)  PRIMARY KEY,
    module_id    VARCHAR(64)  NOT NULL,
    player_id    VARCHAR(64)  NOT NULL,
    score        FLOAT        DEFAULT 0,
    max_streak   INT          DEFAULT 0,
    accuracy     FLOAT        DEFAULT 0,
    speed        FLOAT        DEFAULT 0,
    played_at    DATETIME     NULL,
    duration     FLOAT        DEFAULT 0,
    rounds       INT          DEFAULT 0,
    INDEX idx_player  (player_id),
    INDEX idx_module  (module_id),
    INDEX idx_played  (played_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""


# ===================================================================
# SESSION DB CLASS
# ===================================================================

class SessionDB:
    """MySQL-backed session database.

    Handles connection management, table creation, inserts, and queries.
    Falls back gracefully if MySQL is unavailable.
    """

    def __init__(self):
        """Initialize and ensure the database + table exist."""
        self._connection = None
        self._db_selected = False
        self._available = False
        if MYSQL_AVAILABLE:
            try:
                self._ensure_database()
                self._ensure_table()
                self._available = True
            except Exception as e:
                print(f"[Database] MySQL init failed (non-fatal): {e}")
                self._available = False

    def _get_connection(self, use_database: bool = True):
        """Get a MySQL connection, creating one if needed.

        Handles the case where the first connection is opened without
        a database (to CREATE DATABASE), then subsequent calls need
        a connection WITH the database selected.
        """
        if not MYSQL_AVAILABLE:
            return None

        try:
            # If we need a DB-selected connection but current one isn't, reconnect
            if use_database and not self._db_selected:
                if self._connection and self._connection.is_connected():
                    self._connection.close()
                    self._connection = None

            # Check if existing connection is still alive
            if self._connection and self._connection.is_connected():
                return self._connection

            config = dict(DB_CONFIG)
            if not use_database:
                config.pop("database", None)

            self._connection = mysql.connector.connect(**config)
            self._db_selected = use_database
            return self._connection

        except MySQLError as e:
            print(f"[Database] MySQL connection error: {e}")
            return None

    def _ensure_database(self):
        """Create the database if it doesn't exist."""
        conn = self._get_connection(use_database=False)
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute(CREATE_DB_SQL)
            conn.commit()
            cursor.close()
            # Close this connection so next call gets one with DB selected
            conn.close()
            self._connection = None
            self._db_selected = False
        except MySQLError as e:
            print(f"[Database] Could not create database: {e}")

    def _ensure_table(self):
        """Create the sessions table if it doesn't exist."""
        conn = self._get_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            cursor.execute(CREATE_TABLE_SQL)
            conn.commit()
            cursor.close()
            print("[Database] Sessions table ready")
        except MySQLError as e:
            print(f"[Database] Could not create table: {e}")

    def close(self):
        """Close the database connection."""
        if self._connection and self._connection.is_connected():
            self._connection.close()
            self._connection = None

    # ───────────────────────────────────────────────────────────
    # INSERT
    # ───────────────────────────────────────────────────────────

    def insert_session(
        self,
        session_id: str,
        module_id: str,
        player_id: str,
        score: float = 0,
        max_streak: int = 0,
        accuracy: float = 0,
        speed: float = 0,
        played_at: Optional[str] = None,
        duration: float = 0,
        rounds: int = 0,
    ) -> bool:
        """Insert a new session record.

        Args:
            session_id: Unique session UUID string
            module_id:  Module key (e.g. "grab_sort", "reading")
            player_id:  Child ID string
            score:      Total score achieved
            max_streak: Maximum consecutive correct answers
            accuracy:   Accuracy percentage (0-100)
            speed:      Average seconds per round
            played_at:  ISO datetime string (defaults to now)
            duration:   Total session duration in seconds
            rounds:     Number of rounds/questions played

        Returns:
            True if insertion succeeded, False otherwise
        """
        conn = self._get_connection()
        if not conn:
            return False

        # Parse played_at
        dt = None
        if played_at:
            try:
                dt = datetime.fromisoformat(played_at)
            except (ValueError, TypeError):
                dt = datetime.now()
        else:
            dt = datetime.now()

        sql = """
            INSERT INTO sessions
                (session_id, module_id, player_id, score, max_streak,
                 accuracy, speed, played_at, duration, rounds)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                score = VALUES(score),
                max_streak = VALUES(max_streak),
                accuracy = VALUES(accuracy),
                speed = VALUES(speed)
        """

        try:
            cursor = conn.cursor()
            cursor.execute(sql, (
                session_id, module_id, player_id,
                float(score), int(max_streak), float(accuracy), float(speed),
                dt, float(duration), int(rounds),
            ))
            conn.commit()
            cursor.close()
            return True

        except MySQLError as e:
            print(f"[Database] Insert error: {e}")
            try:
                conn.rollback()
            except Exception:
                pass
            return False

    # ───────────────────────────────────────────────────────────
    # QUERIES
    # ───────────────────────────────────────────────────────────

    def get_sessions(
        self,
        player_id: Optional[str] = None,
        module_id: Optional[str] = None,
        limit: int = 500,
    ) -> List[Dict[str, Any]]:
        """Query sessions with optional filters.

        Returns list of dicts matching the table schema.
        """
        conn = self._get_connection()
        if not conn:
            return []

        conditions = []
        params = []

        if player_id:
            conditions.append("player_id = %s")
            params.append(player_id)
        if module_id:
            conditions.append("module_id = %s")
            params.append(module_id)

        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        sql = f"SELECT * FROM sessions {where} ORDER BY played_at DESC LIMIT %s"
        params.append(limit)

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            cursor.close()

            # Convert datetime objects to strings for JSON compatibility
            for row in rows:
                if row.get("played_at") and isinstance(row["played_at"], datetime):
                    row["played_at"] = row["played_at"].isoformat()

            return rows

        except MySQLError as e:
            print(f"[Database] Query error: {e}")
            return []

    def get_session_count(self, player_id: Optional[str] = None) -> int:
        """Get total session count, optionally filtered by player."""
        conn = self._get_connection()
        if not conn:
            return 0

        try:
            cursor = conn.cursor()
            if player_id:
                cursor.execute("SELECT COUNT(*) FROM sessions WHERE player_id = %s", (player_id,))
            else:
                cursor.execute("SELECT COUNT(*) FROM sessions")
            count = cursor.fetchone()[0]
            cursor.close()
            return count

        except MySQLError as e:
            print(f"[Database] Count error: {e}")
            return 0

    def get_player_stats(self, player_id: str) -> Dict[str, Any]:
        """Get aggregated stats for a player across all modules."""
        conn = self._get_connection()
        if not conn:
            return {}

        sql = """
            SELECT
                module_id,
                COUNT(*)           AS total_sessions,
                ROUND(AVG(score), 1)      AS avg_score,
                MAX(score)                AS best_score,
                MAX(max_streak)           AS best_streak,
                ROUND(AVG(accuracy), 1)   AS avg_accuracy,
                ROUND(AVG(speed), 2)      AS avg_speed,
                ROUND(SUM(duration), 0)   AS total_time_seconds
            FROM sessions
            WHERE player_id = %s
            GROUP BY module_id
            ORDER BY module_id
        """

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, (player_id,))
            rows = cursor.fetchall()
            cursor.close()
            return {
                "player_id": player_id,
                "modules": {row["module_id"]: row for row in rows},
                "total_sessions": sum(r["total_sessions"] for r in rows),
            }

        except MySQLError as e:
            print(f"[Database] Stats error: {e}")
            return {}

    def get_module_leaderboard(self, module_id: str, limit: int = 10) -> List[Dict]:
        """Get top players for a specific module by average score."""
        conn = self._get_connection()
        if not conn:
            return []

        sql = """
            SELECT
                player_id,
                COUNT(*)               AS sessions_played,
                ROUND(AVG(score), 1)   AS avg_score,
                MAX(max_streak)        AS best_streak,
                ROUND(AVG(accuracy), 1) AS avg_accuracy
            FROM sessions
            WHERE module_id = %s
            GROUP BY player_id
            ORDER BY avg_score DESC
            LIMIT %s
        """

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, (module_id, limit))
            rows = cursor.fetchall()
            cursor.close()
            return rows

        except MySQLError as e:
            print(f"[Database] Leaderboard error: {e}")
            return []

    # ───────────────────────────────────────────────────────────
    # MIGRATION: JSON -> MySQL
    # ───────────────────────────────────────────────────────────

    def migrate_json_sessions(self, sessions_dir: Optional[str] = None) -> int:
        """Import all existing JSON session files into MySQL.

        Skips sessions that already exist (based on session_id).
        Returns the number of newly imported sessions.
        """
        if not sessions_dir:
            sessions_dir = os.path.join(PROJECT_ROOT, "data", "sessions")

        if not os.path.isdir(sessions_dir):
            print(f"[Database] Sessions directory not found: {sessions_dir}")
            return 0

        json_files = glob.glob(os.path.join(sessions_dir, "*.json"))
        if not json_files:
            print("[Database] No JSON session files found")
            return 0

        imported = 0
        skipped = 0
        errors = 0

        print(f"[Database] Migrating {len(json_files)} JSON session files...")

        for filepath in json_files:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)

                session_id = data.get("session_id", "")
                if not session_id:
                    errors += 1
                    continue

                module_id = data.get("module_name", "unknown")
                player_id = data.get("child_id", "unknown")
                # Robust Accuracy Extraction
                accuracy = 0.0
                candidates = []
                
                # 1. Check module_extras
                extras = data.get("module_extras", {})
                if isinstance(extras, dict):
                    if "accuracy" in extras and extras["accuracy"] is not None:
                        candidates.append(extras["accuracy"])
                    nested_metrics = extras.get("metrics", {})
                    if isinstance(nested_metrics, dict) and "accuracy" in nested_metrics and nested_metrics["accuracy"] is not None:
                        candidates.append(nested_metrics["accuracy"])
                        
                # 2. Check metrics dict
                metrics = data.get("metrics", {})
                if isinstance(metrics, dict) and "accuracy" in metrics and metrics["accuracy"] is not None:
                    candidates.append(metrics["accuracy"])
                    
                # 3. Check top-level 'accuracy'
                if "accuracy" in data and data["accuracy"] is not None:
                    candidates.append(data["accuracy"])

                # Try to find a non-zero candidate first
                acc_found = False
                for raw_acc in candidates:
                    try:
                        acc_val = float(raw_acc)
                        if acc_val != 0.0:
                            accuracy = acc_val * 100.0 if 0.0 < acc_val <= 1.0 else min(acc_val, 100.0)
                            acc_found = True
                            break
                    except (ValueError, TypeError):
                        continue
                        
                # Fallback to zero if all candidates were zero
                if not acc_found:
                    for raw_acc in candidates:
                        try:
                            acc_val = float(raw_acc)
                            if acc_val == 0.0:
                                accuracy = 0.0
                                acc_found = True
                                break
                        except (ValueError, TypeError):
                            continue

                # Robust Max Streak Extraction
                max_streak = 0
                
                # Check metrics
                metrics = data.get("metrics", {})
                if isinstance(metrics, dict):
                    max_streak = metrics.get("max_streak", 0) or metrics.get("streak", 0) or 0
                
                # Check module_extras
                extras = data.get("module_extras", {})
                if isinstance(extras, dict) and not max_streak:
                    max_streak = extras.get("max_streak", 0) or extras.get("streak", 0) or 0
                    if not max_streak:
                        nested_metrics = extras.get("metrics", {})
                        if isinstance(nested_metrics, dict):
                            max_streak = nested_metrics.get("max_streak", 0) or nested_metrics.get("streak", 0) or 0

                # Robust Score Extraction
                score = data.get("score", 0)
                if score == 0:
                    metrics = data.get("metrics", {})
                    if isinstance(metrics, dict):
                        score = metrics.get("score", 0)
                    extras = data.get("module_extras", {})
                    if isinstance(extras, dict) and score == 0:
                        score = extras.get("score", 0)
                        if score == 0:
                            nested_metrics = extras.get("metrics", {})
                            if isinstance(nested_metrics, dict):
                                score = nested_metrics.get("score", 0)

                # Robust played_at / date extraction
                played_at = data.get("date") or data.get("played_at") or data.get("timestamp")
                
                # Robust duration / duration_seconds extraction
                duration = data.get("duration_seconds") or data.get("duration") or data.get("total_duration") or 0.0
                if isinstance(duration, (int, float)):
                    duration = float(duration)
                else:
                    try:
                        duration = float(duration)
                    except (ValueError, TypeError):
                        duration = 0.0

                # Robust rounds / rounds_played extraction
                rounds = data.get("rounds_played") or data.get("rounds") or 0
                if not rounds:
                    # Check nested metrics / module_extras
                    metrics_dict = data.get("metrics", {})
                    if isinstance(metrics_dict, dict):
                        rounds = metrics_dict.get("rounds") or metrics_dict.get("rounds_played") or metrics_dict.get("total_rounds") or metrics_dict.get("levels_completed") or 0
                    
                    if not rounds:
                        extras_dict = data.get("module_extras", {})
                        if isinstance(extras_dict, dict):
                            rounds = extras_dict.get("rounds") or extras_dict.get("rounds_played") or extras_dict.get("total_rounds") or extras_dict.get("levels_completed") or extras_dict.get("attempts") or 0
                            if not rounds:
                                nested_metrics = extras_dict.get("metrics", {})
                                if isinstance(nested_metrics, dict):
                                    rounds = nested_metrics.get("rounds") or nested_metrics.get("rounds_played") or nested_metrics.get("total_rounds") or nested_metrics.get("levels_completed") or 0
                if isinstance(rounds, (int, float)):
                    rounds = int(rounds)
                else:
                    try:
                        rounds = int(rounds)
                    except (ValueError, TypeError):
                        rounds = 0

                # Compute speed (seconds per round)
                speed = 0
                if rounds and rounds > 0:
                    speed = round(duration / rounds, 2)

                ok = self.insert_session(
                    session_id=session_id,
                    module_id=module_id,
                    player_id=player_id,
                    score=score,
                    max_streak=int(max_streak),
                    accuracy=round(accuracy, 1),
                    speed=speed,
                    played_at=played_at,
                    duration=duration,
                    rounds=rounds,
                )

                if ok:
                    imported += 1
                else:
                    skipped += 1

            except (json.JSONDecodeError, KeyError) as e:
                print(f"[Database] JSON/Key error in {filepath}: {e}")
                errors += 1
                continue
            except Exception as e:
                import traceback
                print(f"[Database] Error migrating {filepath}: {e}")
                traceback.print_exc()
                errors += 1
                continue

        print(f"[Database] Migration complete: {imported} imported, {skipped} skipped, {errors} errors")
        return imported


# ===================================================================
# MODULE-LEVEL CONVENIENCE
# ===================================================================

# Singleton instance
_db_instance: Optional[SessionDB] = None


def get_db() -> SessionDB:
    """Get the shared SessionDB instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = SessionDB()
    return _db_instance


def init_db() -> SessionDB:
    """Initialize (or re-initialize) the database. Returns the instance."""
    global _db_instance
    _db_instance = SessionDB()
    return _db_instance


# ===================================================================
# CLI TEST
# ===================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  Smart Learning - MySQL Database Setup")
    print("=" * 60)

    db = init_db()

    # Check connection
    conn = db._get_connection()
    if conn and conn.is_connected():
        print("[OK] Connected to MySQL")
        info = conn.get_server_info()
        print(f"[OK] Server version: {info}")
    else:
        print("[FAIL] Could not connect to MySQL")
        sys.exit(1)

    # Migrate existing sessions
    count = db.migrate_json_sessions()
    print(f"\n[OK] Total sessions in database: {db.get_session_count()}")

    # Show sample data
    sessions = db.get_sessions(limit=5)
    if sessions:
        print(f"\nSample sessions (latest 5):")
        for s in sessions:
            print(f"  {s['module_id']:<20} player={s['player_id']:<12} "
                  f"score={s['score']:<6} acc={s['accuracy']:.1f}%")

    db.close()
    print("\n[OK] Database setup complete!")
