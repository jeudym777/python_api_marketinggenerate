"""
Database initialization and management.
Currently a placeholder for future SQLite integration.
"""

import sqlite3
import os
from app.config import settings
from app.utils.logger import logger

DATABASE_PATH = os.path.join(settings.storage_dir, "app.db")


def init_db() -> None:
    """
    Initialize database tables if they don't exist.
    This is a placeholder for future database schema.
    """
    try:
        # Ensure storage directory exists
        os.makedirs(settings.storage_dir, exist_ok=True)

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Create jobs table for metadata storage
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                company_label TEXT NOT NULL,
                manual_text TEXT,
                brand_axes TEXT,
                num_phrases INTEGER,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                metadata TEXT
            )
            """
        )

        # Create phrases table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS phrases (
                id TEXT PRIMARY KEY,
                job_id TEXT NOT NULL,
                text TEXT NOT NULL,
                tone TEXT,
                objective TEXT,
                status TEXT DEFAULT 'generated',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (job_id) REFERENCES jobs(id)
            )
            """
        )

        # Create images table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY,
                job_id TEXT NOT NULL,
                phrase_id TEXT NOT NULL,
                prompt_used TEXT,
                provider TEXT,
                image_url TEXT,
                local_path TEXT,
                status TEXT DEFAULT 'generated',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (job_id) REFERENCES jobs(id),
                FOREIGN KEY (phrase_id) REFERENCES phrases(id)
            )
            """
        )

        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")

    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {str(e)}")
        raise


def get_db_connection() -> sqlite3.Connection:
    """
    Get a database connection.

    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn
