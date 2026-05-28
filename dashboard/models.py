"""
Dashboard Data Models — SQLAlchemy ORM for SQLite
===================================================
Two tables: children and sessions. Maps directly to the metrics
dicts produced by every module's run() call.
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Child(db.Model):
    """Child profile stored in the dashboard database."""
    __tablename__ = "children"

    id         = db.Column(db.String(64), primary_key=True)
    name       = db.Column(db.String(128), nullable=False)
    age        = db.Column(db.Integer, default=5)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sessions   = db.relationship("Session", backref="child", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "session_count": len(self.sessions),
        }


class Session(db.Model):
    """A single game session logged after every module run()."""
    __tablename__ = "sessions"

    id              = db.Column(db.Integer, primary_key=True, autoincrement=True)
    child_id        = db.Column(db.String(64), db.ForeignKey("children.id"), nullable=False)
    module          = db.Column(db.String(64), nullable=False)
    played_at       = db.Column(db.DateTime, default=datetime.utcnow)
    duration        = db.Column(db.Float, default=0.0)
    score           = db.Column(db.Float, default=0.0)
    accuracy        = db.Column(db.Float, default=0.0)       # 0.0-1.0
    rounds_played   = db.Column(db.Integer, default=0)

    # Module-specific columns (nullable — each module uses different ones)
    pairs_found      = db.Column(db.Integer)
    total_flips      = db.Column(db.Integer)
    levels_completed = db.Column(db.Integer)
    scenarios_done   = db.Column(db.Integer)
    words_completed  = db.Column(db.Integer)
    objects_sorted   = db.Column(db.Integer)
    riddles_solved   = db.Column(db.Integer)
    avg_clues_used   = db.Column(db.Float)
    total_stars      = db.Column(db.Integer)
    poses_matched    = db.Column(db.Integer)
    avg_similarity   = db.Column(db.Float)

    def to_dict(self):
        return {
            "id": self.id,
            "child_id": self.child_id,
            "module": self.module,
            "played_at": self.played_at.isoformat() if self.played_at else None,
            "duration": self.duration,
            "score": self.score,
            "accuracy": self.accuracy,
            "rounds_played": self.rounds_played,
        }
