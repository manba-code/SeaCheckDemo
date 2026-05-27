import sqlite3
import json
import os
from datetime import datetime


class DatabaseManager:
    def __init__(self, db_path='sea_check.db'):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detection_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                crew_id TEXT DEFAULT 'default',
                face_emotion TEXT,
                face_confidence REAL,
                pose_psychology TEXT,
                pose_confidence REAL,
                speech_psychology TEXT,
                speech_confidence REAL,
                combined_psychology TEXT,
                combined_confidence REAL,
                warning_level INTEGER DEFAULT 0,
                suggestion TEXT
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS warning_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                crew_id TEXT DEFAULT 'default',
                warning_level INTEGER,
                psychology TEXT,
                duration_minutes REAL,
                signals TEXT,
                intervention TEXT,
                status TEXT DEFAULT 'active'
            )
        ''')

        conn.commit()
        conn.close()

    def save_detection(self, face_result, pose_result, speech_result,
                       emotion_result, warning_result, suggestion_result):
        conn = self._get_connection()
        cursor = conn.cursor()

        suggestion_text = ''
        if suggestion_result.get('scripts'):
            suggestion_text = '; '.join(suggestion_result['scripts'][:3])

        cursor.execute('''
            INSERT INTO detection_records 
            (face_emotion, face_confidence, pose_psychology, pose_confidence,
             speech_psychology, speech_confidence, combined_psychology, 
             combined_confidence, warning_level, suggestion)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            face_result.get('emotion', 'unknown') if face_result.get('detected') else None,
            face_result.get('confidence', 0) if face_result.get('detected') else 0,
            pose_result.get('psychology', 'unknown') if pose_result.get('detected') else None,
            pose_result.get('confidence', 0) if pose_result.get('detected') else 0,
            speech_result.get('psychology', 'unknown') if speech_result.get('detected') else None,
            speech_result.get('confidence', 0) if speech_result.get('detected') else 0,
            emotion_result.get('psychology', 'unknown'),
            emotion_result.get('confidence', 0),
            warning_result.get('level', 0),
            suggestion_text,
        ))

        record_id = cursor.lastrowid

        if warning_result.get('level', 0) >= 1:
            signals_json = json.dumps(warning_result.get('signals_detected', []),
                                      ensure_ascii=False)
            cursor.execute('''
                INSERT INTO warning_logs 
                (warning_level, psychology, duration_minutes, signals, intervention)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                warning_result.get('level', 0),
                warning_result.get('psychology', emotion_result.get('psychology', '')),
                warning_result.get('duration_minutes', 0),
                signals_json,
                warning_result.get('intervention', ''),
            ))

        conn.commit()
        conn.close()
        return record_id

    def get_recent_detections(self, limit=50):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM detection_records 
            ORDER BY timestamp DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_active_warnings(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM warning_logs 
            WHERE status = 'active'
            ORDER BY timestamp DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def resolve_warning(self, warning_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE warning_logs SET status = 'resolved' 
            WHERE id = ?
        ''', (warning_id,))
        conn.commit()
        conn.close()

    def get_warning_stats(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT warning_level, COUNT(*) as count 
            FROM warning_logs 
            GROUP BY warning_level
        ''')
        rows = cursor.fetchall()
        stats = {row['warning_level']: row['count'] for row in rows}
        conn.close()
        return stats
