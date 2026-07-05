import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folder_name TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            source_type TEXT NOT NULL,
            source_url TEXT,
            duration INTEGER,
            file_size INTEGER,
            status TEXT DEFAULT 'processing',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def create_video(folder_name, title, source_type, source_url=None):
    with get_db() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO videos (folder_name, title, source_type, source_url, status)
            VALUES (?, ?, ?, ?, 'processing')
            ON CONFLICT(folder_name) DO UPDATE SET
                status = 'processing',
                updated_at = CURRENT_TIMESTAMP
        """, (folder_name, title, source_type, source_url))
        return c.lastrowid

def update_video(folder_name, **kwargs):
    with get_db() as conn:
        c = conn.cursor()
        fields = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [folder_name]
        c.execute(f"UPDATE videos SET {fields}, updated_at = CURRENT_TIMESTAMP WHERE folder_name = ?", values)

def get_video(folder_name):
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM videos WHERE folder_name = ?", (folder_name,))
        video = c.fetchone()
    return dict(video) if video else None

def get_all_videos():
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM videos ORDER BY created_at DESC")
        videos = [dict(row) for row in c.fetchall()]
    return videos

def delete_video(folder_name):
    with get_db() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM videos WHERE folder_name = ?", (folder_name,))
