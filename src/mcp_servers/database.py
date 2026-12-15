import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR/"data"
DB_PATH = DATA_DIR/"memories.db"

def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database():
    with get_connection() as conn:
        conn.executescript(
            """ 
            CREATE TABLE IF NOT EXISTS memories(
                id  INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                memory_type TEXT NOT NULL DEFAULT general,
                occured_at TEXT,
                importance INTEGER NOT NULL DEFAULT 3
                CHECK (importance BETWEEN 1 AND 5),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS tags(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE
            );
            
            CREATE TABLE IF NOT EXISTS memory_tags(
                memory_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                PRIMARY KEY(memory_id, tag_id),
                FOREIGN KEY(memory_id)
                REFERENCES memories(id) ON DELETE CASCADE,
                FOREIGN KEY(tag_id)
                REFERENCES tags(id) ON DELETE CASCADE
            );
            
            CREATE TABLE IF NOT EXISTS memory_links(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_memory_id INTEGER NOT NULL,
                target_memory_id INTEGER NOT NULL,
                relation TEXT NOT NULL DEFAULT 'related_to',
                CHECK (source_memory_id != target_memory_id),
                UNIQUE(
                    source_memory_id,
                    target_memory_id,
                    relation
                ),
                FOREIGN KEY (source_memory_id)
                REFERENCES memories(id) ON DELETE CASCADE,
                FOREIGN KEY (target_memory_id)
                REFERENCES memories(id) ON DELETE CASCADE
            );
            """
        )
        
if __name__ == '__main__':
    initialize_database()
    print("DB connection successsfull!!\n")
    print(DB_PATH)
    