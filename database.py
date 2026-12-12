# CIS 117 Final Project - Vocabulary Quest
# Name: Aung Myo Myat
# File: database.py
# Description: Save and retrieve study sessions.

import sqlite3
import json
from pathlib import Path


DATABASE = Path(__file__).with_name("vocabulary.db")


def initialize_database():
    """Create the study sessions table if needed."""

    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                language TEXT NOT NULL,
                topic TEXT NOT NULL,
                vocabulary TEXT NOT NULL,
                score INTEGER,
                total_questions INTEGER,
                date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_vocabulary(language, topic, vocabulary):
    """Save vocabulary and return the session ID."""

    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.execute("""
            INSERT INTO study_sessions
            (language, topic, vocabulary)
            VALUES (?, ?, ?)
        """, (
            language,
            topic,
            json.dumps(vocabulary, ensure_ascii=False)
        ))

        return cursor.lastrowid


def save_score(session_id, score, total):
    """Update a study session with the quiz score."""

    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            UPDATE study_sessions
            SET score = ?, total_questions = ?
            WHERE id = ?
        """, (score, total, session_id))


def get_history():
    """Retrieve all saved study sessions."""

    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT * FROM study_sessions
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]