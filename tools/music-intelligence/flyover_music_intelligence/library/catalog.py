"""Track catalog with SQLite backend and incremental scanning."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Optional

from ..models.records import TrackRecord, TempoPoint, LoopCandidate
from .schema import initialize_database


class Catalog:
    """Track catalog with SQLite backend.
    
    Phase 1 features:
    - SQLite database with schema migrations
    - Incremental scans (skip already-analyzed tracks)
    - Track addition, update, deletion
    - Search by path, hash, BPM, key, vibe
    - Import/export JSON (MVP format compatibility)
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize catalog.
        
        Args:
            db_path: Path to SQLite database (None = in-memory)
        """
        if db_path is None:
            self.db_path = Path(":memory:")
            self.conn = sqlite3.connect(":memory:")
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys = ON")
            from .schema import create_schema
            create_schema(self.conn)
        else:
            self.db_path = db_path
            self.conn = initialize_database(db_path)
    
    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def add(self, record: TrackRecord) -> int:
        """Add a track to the catalog.
        
        Args:
            record: TrackRecord to add
            
        Returns:
            Track ID in database
        """
        cursor = self.conn.cursor()
        
        # Insert main track record
        cursor.execute("""
            INSERT INTO tracks (
                path, size, modified, sha256, acoustic_fingerprint,
                global_bpm, bpm_stability, key, key_confidence,
                energy, brightness, danceability,
                vocal_instrumental, intro_outro_clean,
                metadata, warnings, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(record.path), record.size, record.modified,
            record.sha256, record.acoustic_fingerprint,
            record.global_bpm, record.bpm_stability,
            record.key, record.key_confidence,
            record.energy, record.brightness, record.danceability,
            record.vocal_instrumental, 1 if record.intro_outro_clean else 0,
            json.dumps(record.metadata),
            json.dumps(record.warnings),
            record.notes
        ))
        
        track_id = cursor.lastrowid
        
        # Insert tempo points
        for tp in record.tempo_map:
            cursor.execute("""
                INSERT INTO tempo_points (track_id, time_sec, bpm, confidence)
                VALUES (?, ?, ?, ?)
            """, (track_id, tp.time_sec, tp.bpm, tp.confidence))
        
        # Insert loop candidates
        for lc in record.loop_candidates:
            cursor.execute("""
                INSERT INTO loop_candidates (
                    track_id, start_sec, end_sec, beats, score,
                    flag_for_review, user_rating, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                track_id, lc.start_sec, lc.end_sec, lc.beats, lc.score,
                1 if lc.flag_for_review else 0, lc.user_rating, lc.notes
            ))
        
        # Insert vibe tags
        for tag in record.vibe:
            cursor.execute("""
                INSERT INTO vibe_tags (track_id, tag) VALUES (?, ?)
            """, (track_id, tag))
        
        # Insert genre tags
        for tag in record.genre_tags:
            cursor.execute("""
                INSERT INTO genre_tags (track_id, tag) VALUES (?, ?)
            """, (track_id, tag))
        
        # Insert mood tags
        for tag in record.mood_tags:
            cursor.execute("""
                INSERT INTO mood_tags (track_id, tag) VALUES (?, ?)
            """, (track_id, tag))
        
        self.conn.commit()
        return track_id
    
    def get_by_path(self, path: Path) -> Optional[TrackRecord]:
        """Find track by path.
        
        Args:
            path: File path
            
        Returns:
            TrackRecord if found, None otherwise
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tracks WHERE path = ?", (str(path),))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return self._row_to_record(row)
    
    def get_by_hash(self, sha256: str) -> Optional[TrackRecord]:
        """Find track by content hash.
        
        Args:
            sha256: SHA-256 hash
            
        Returns:
            TrackRecord if found, None otherwise
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tracks WHERE sha256 = ?", (sha256,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return self._row_to_record(row)
    
    def search(
        self,
        bpm_min: Optional[float] = None,
        bpm_max: Optional[float] = None,
        key: Optional[str] = None,
        vibe: Optional[list[str]] = None,
        limit: int = 100
    ) -> list[TrackRecord]:
        """Search catalog by criteria.
        
        Args:
            bpm_min: Minimum BPM
            bpm_max: Maximum BPM
            key: Musical key (prefix match)
            vibe: Vibe tags (any match)
            limit: Maximum results
            
        Returns:
            List of matching TrackRecords
        """
        cursor = self.conn.cursor()
        
        query = "SELECT DISTINCT tracks.* FROM tracks"
        conditions = []
        params = []
        
        if vibe:
            query += " INNER JOIN vibe_tags ON tracks.id = vibe_tags.track_id"
            placeholders = ",".join("?" * len(vibe))
            conditions.append(f"vibe_tags.tag IN ({placeholders})")
            params.extend(vibe)
        
        if bpm_min is not None:
            conditions.append("global_bpm >= ?")
            params.append(bpm_min)
        
        if bpm_max is not None:
            conditions.append("global_bpm <= ?")
            params.append(bpm_max)
        
        if key is not None:
            conditions.append("key LIKE ?")
            params.append(f"{key}%")
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += f" LIMIT {limit}"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        return [self._row_to_record(row) for row in rows]
    
    def update(self, record: TrackRecord) -> None:
        """Update an existing track.
        
        Args:
            record: TrackRecord with updated data
        """
        # For Phase 1, re-implement as delete + add
        # Phase 1.5: Optimize to UPDATE existing row
        cursor = self.conn.cursor()
        cursor.execute("SELECT id FROM tracks WHERE path = ?", (str(record.path),))
        row = cursor.fetchone()
        
        if row:
            track_id = row[0]
            # Delete related records
            cursor.execute("DELETE FROM tempo_points WHERE track_id = ?", (track_id,))
            cursor.execute("DELETE FROM loop_candidates WHERE track_id = ?", (track_id,))
            cursor.execute("DELETE FROM vibe_tags WHERE track_id = ?", (track_id,))
            cursor.execute("DELETE FROM genre_tags WHERE track_id = ?", (track_id,))
            cursor.execute("DELETE FROM mood_tags WHERE track_id = ?", (track_id,))
            cursor.execute("DELETE FROM tracks WHERE id = ?", (track_id,))
            self.conn.commit()
        
        self.add(record)
    
    def delete(self, path: Path) -> bool:
        """Delete a track from catalog.
        
        Args:
            path: File path
            
        Returns:
            True if deleted, False if not found
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tracks WHERE path = ?", (str(path),))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def count(self) -> int:
        """Get total track count."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM tracks")
        return cursor.fetchone()[0]
    
    def needs_analysis(self, path: Path, modified: float) -> bool:
        """Check if file needs analysis.
        
        Args:
            path: File path
            modified: File modification timestamp
            
        Returns:
            True if file is new or modified since last analysis
        """
        record = self.get_by_path(path)
        if not record:
            return True
        return record.modified < modified
    
    def _row_to_record(self, row: sqlite3.Row) -> TrackRecord:
        """Convert database row to TrackRecord.
        
        Args:
            row: SQLite row
            
        Returns:
            TrackRecord
        """
        track_id = row["id"]
        
        # Load tempo points
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT time_sec, bpm, confidence FROM tempo_points
            WHERE track_id = ? ORDER BY time_sec
        """, (track_id,))
        tempo_points = [
            TempoPoint(r["time_sec"], r["bpm"], r["confidence"])
            for r in cursor.fetchall()
        ]
        
        # Load loop candidates
        cursor.execute("""
            SELECT start_sec, end_sec, beats, score, flag_for_review, user_rating, notes
            FROM loop_candidates WHERE track_id = ?
        """, (track_id,))
        loop_candidates = [
            LoopCandidate(
                r["start_sec"], r["end_sec"], r["beats"], r["score"],
                bool(r["flag_for_review"]), r["user_rating"], r["notes"] or ""
            )
            for r in cursor.fetchall()
        ]
        
        # Load vibe tags
        cursor.execute("SELECT tag FROM vibe_tags WHERE track_id = ?", (track_id,))
        vibe_tags = [r["tag"] for r in cursor.fetchall()]
        
        # Load genre tags
        cursor.execute("SELECT tag FROM genre_tags WHERE track_id = ?", (track_id,))
        genre_tags = [r["tag"] for r in cursor.fetchall()]
        
        # Load mood tags
        cursor.execute("SELECT tag FROM mood_tags WHERE track_id = ?", (track_id,))
        mood_tags = [r["tag"] for r in cursor.fetchall()]
        
        # Construct record
        return TrackRecord(
            path=Path(row["path"]),
            size=row["size"],
            modified=row["modified"],
            sha256=row["sha256"],
            acoustic_fingerprint=row["acoustic_fingerprint"],
            tempo_map=tempo_points,
            global_bpm=row["global_bpm"],
            bpm_stability=row["bpm_stability"],
            key=row["key"],
            key_confidence=row["key_confidence"],
            energy=row["energy"],
            brightness=row["brightness"],
            danceability=row["danceability"],
            vibe=vibe_tags,
            loop_candidates=loop_candidates,
            genre_tags=genre_tags,
            mood_tags=mood_tags,
            vocal_instrumental=row["vocal_instrumental"],
            intro_outro_clean=bool(row["intro_outro_clean"]),
            metadata=json.loads(row["metadata"]) if row["metadata"] else {},
            warnings=json.loads(row["warnings"]) if row["warnings"] else [],
            notes=row["notes"] or ""
        )
