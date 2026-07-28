"""SQLite schema definitions and migrations for Music Intelligence catalog."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

# Schema version for migrations
SCHEMA_VERSION = 1


def create_schema(conn: sqlite3.Connection) -> None:
    """Create initial database schema.
    
    Tables:
    - tracks: Main track catalog
    - tempo_points: Dynamic tempo map points
    - loop_candidates: Detected loop regions
    - vibe_tags: Many-to-many vibe associations
    - genre_tags: Many-to-many genre associations (Phase 2)
    - mood_tags: Many-to-many mood associations (Phase 2)
    - scan_jobs: Scan job history and status
    - schema_version: Migration tracking
    """
    cursor = conn.cursor()
    
    # Schema version tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schema_version (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Main tracks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tracks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT UNIQUE NOT NULL,
            size INTEGER NOT NULL,
            modified REAL NOT NULL,
            sha256 TEXT,
            acoustic_fingerprint TEXT,
            
            -- Audio analysis
            global_bpm REAL,
            bpm_stability REAL,
            key TEXT,
            key_confidence REAL,
            energy REAL,
            brightness REAL,
            danceability REAL,
            
            -- Semantic analysis (Phase 2)
            vocal_instrumental TEXT,
            intro_outro_clean INTEGER DEFAULT 0,
            
            -- Metadata (JSON blob)
            metadata TEXT,
            
            -- Analysis status
            analyzed_at TEXT,
            analysis_version TEXT,
            warnings TEXT,
            notes TEXT,
            
            -- Timestamps
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            
            -- Indexes
            CONSTRAINT tracks_sha256_idx UNIQUE (sha256)
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tracks_path ON tracks(path)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tracks_sha256 ON tracks(sha256)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tracks_bpm ON tracks(global_bpm)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tracks_key ON tracks(key)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tracks_modified ON tracks(modified)")
    
    # Tempo map points
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tempo_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            track_id INTEGER NOT NULL,
            time_sec REAL NOT NULL,
            bpm REAL NOT NULL,
            confidence REAL NOT NULL DEFAULT 1.0,
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tempo_points_track ON tempo_points(track_id)")
    
    # Loop candidates
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS loop_candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            track_id INTEGER NOT NULL,
            start_sec REAL NOT NULL,
            end_sec REAL NOT NULL,
            beats INTEGER NOT NULL,
            score REAL NOT NULL,
            flag_for_review INTEGER DEFAULT 0,
            user_rating INTEGER,
            notes TEXT,
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_loop_candidates_track ON loop_candidates(track_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_loop_candidates_flagged ON loop_candidates(flag_for_review)")
    
    # Vibe tags (many-to-many)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vibe_tags (
            track_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            PRIMARY KEY (track_id, tag),
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_vibe_tags_tag ON vibe_tags(tag)")
    
    # Genre tags (Phase 2)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS genre_tags (
            track_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            PRIMARY KEY (track_id, tag),
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_genre_tags_tag ON genre_tags(tag)")
    
    # Mood tags (Phase 2)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_tags (
            track_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            PRIMARY KEY (track_id, tag),
            FOREIGN KEY (track_id) REFERENCES tracks(id) ON DELETE CASCADE
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_mood_tags_tag ON mood_tags(tag)")
    
    # Scan jobs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            root_path TEXT NOT NULL,
            status TEXT NOT NULL,  -- 'running', 'completed', 'cancelled', 'failed'
            total_files INTEGER DEFAULT 0,
            processed_files INTEGER DEFAULT 0,
            skipped_files INTEGER DEFAULT 0,
            error_files INTEGER DEFAULT 0,
            started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            completed_at TEXT,
            error_message TEXT,
            log_path TEXT
        )
    """)
    
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scan_jobs_status ON scan_jobs(status)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_scan_jobs_started ON scan_jobs(started_at)")
    
    conn.commit()


def get_schema_version(conn: sqlite3.Connection) -> int:
    """Get current schema version."""
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT MAX(version) FROM schema_version")
        result = cursor.fetchone()
        return result[0] if result and result[0] else 0
    except sqlite3.OperationalError:
        # Table doesn't exist
        return 0


def migrate(conn: sqlite3.Connection, target_version: Optional[int] = None) -> None:
    """Run schema migrations.
    
    Args:
        conn: Database connection
        target_version: Target schema version (defaults to latest)
    """
    if target_version is None:
        target_version = SCHEMA_VERSION
    
    current_version = get_schema_version(conn)
    
    if current_version >= target_version:
        return
    
    # Migration steps
    migrations = {
        # 0 -> 1: Initial schema
        1: lambda c: create_schema(c),
        
        # Future migrations:
        # 2: lambda c: add_acoustic_fingerprint_index(c),
        # 3: lambda c: add_phrase_boundaries_table(c),
    }
    
    for version in range(current_version + 1, target_version + 1):
        if version in migrations:
            migrations[version](conn)
            cursor = conn.cursor()
            cursor.execute("INSERT OR IGNORE INTO schema_version (version) VALUES (?)", (version,))
            conn.commit()


def initialize_database(db_path: Path) -> sqlite3.Connection:
    """Initialize database with schema.
    
    Args:
        db_path: Path to SQLite database file
        
    Returns:
        Database connection
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row  # Enable column access by name
    
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON")
    
    # Run migrations
    migrate(conn)
    
    return conn
