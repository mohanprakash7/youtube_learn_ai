import sqlite3

def init_qa_table():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS qa_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id INTEGER,
            question TEXT,
            answer TEXT
        )
    """)
    conn.commit()
    conn.close()
