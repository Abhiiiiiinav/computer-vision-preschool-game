"""
Data Schema — Blueprint for the School Database
==================================================
Defines the structure for teachers, classes, and students.
All data lives in one file: data/school_data.json

Usage:
    from core.data_schema import create_empty_database, create_student
"""

import json
import os
from datetime import datetime

SCHEMA_VERSION = "1.0"


def create_empty_database():
    """Create an empty school database structure."""
    return {
        "schema_version": SCHEMA_VERSION,
        "school_name": "My School",
        "teachers": {},
        "students": {},
        "classes": {},
    }


def create_teacher(name, teacher_id, pin="1234"):
    """Create a teacher profile dict."""
    return {
        "teacher_id": teacher_id,
        "name": name,
        "pin": pin,
        "class_ids": [],
        "created_date": datetime.now().strftime("%Y-%m-%d"),
    }


def create_class(class_name, class_id, teacher_id, age_range):
    """Create a class dict."""
    return {
        "class_id": class_id,
        "name": class_name,
        "teacher_id": teacher_id,
        "age_range": age_range,
        "student_ids": [],
        "created_date": datetime.now().strftime("%Y-%m-%d"),
    }


def create_student(name, student_id, class_id, age,
                   avatar_animal="elephant", avatar_color="blue",
                   qr_code=None):
    """Create a student profile dict with full summary block."""
    return {
        "student_id": student_id,
        "name": name,
        "class_id": class_id,
        "age": age,
        "avatar_animal": avatar_animal,
        "avatar_color": avatar_color,
        "qr_code": qr_code,
        "enrolled_date": datetime.now().strftime("%Y-%m-%d"),

        "summary": {
            "total_sessions": 0,
            "total_play_time_min": 0,
            "last_played": None,
            "current_difficulty": {},
            "domain_scores": {
                "gross_motor": 0,
                "cognitive": 0,
                "language": 0,
                "fine_motor": 0,
                "social_emotional": 0,
            },
            "velocity": {
                "gross_motor": 0,
                "cognitive": 0,
                "language": 0,
                "fine_motor": 0,
                "social_emotional": 0,
            },
        },

        "achievements": {},
        "sessions": [],
    }
