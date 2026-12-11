
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "instance"
DATABASE_PATH = DATABASE_DIR / "app.db"


# Connect to database
def get_db_connection():

    DATABASE_DIR.mkdir(exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Create database tables
def init_db():

    connection = get_db_connection()

    try:

        connection.executescript("""

        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,

            role TEXT NOT NULL DEFAULT 'user'
            CHECK(role IN ('user', 'admin')),

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );


        CREATE TABLE IF NOT EXISTS files (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            original_name TEXT NOT NULL,
            storage_name TEXT NOT NULL UNIQUE,
            mime_type TEXT,
            size_bytes INTEGER,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(owner_id)
            REFERENCES users(id)
            ON DELETE CASCADE
        );


        CREATE TABLE IF NOT EXISTS permissions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            access_level TEXT NOT NULL
            CHECK(access_level IN ('view', 'download', 'edit')),

            granted_by INTEGER NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(file_id, user_id),

            FOREIGN KEY(file_id)
            REFERENCES files(id)
            ON DELETE CASCADE,

            FOREIGN KEY(user_id)
            REFERENCES users(id)
            ON DELETE CASCADE,

            FOREIGN KEY(granted_by)
            REFERENCES users(id)
        );

        """)

        connection.commit()

        print("All database tables created successfully!")

    except sqlite3.Error as error:

        connection.rollback()

        print("Database error:", error)

        raise

    finally:

        connection.close()
