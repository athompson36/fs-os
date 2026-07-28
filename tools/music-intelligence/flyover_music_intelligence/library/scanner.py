"""Incremental audio file scanner with background job support."""
from __future__ import annotations

import os
import sqlite3
import time
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

from ..analysis.interfaces import AudioAnalyzer
from ..models.records import TrackRecord
from .catalog import Catalog


class ScanJob:
    """Background scan job with progress tracking."""
    
    def __init__(
        self,
        job_id: int,
        root_path: Path,
        catalog: Catalog,
        analyzer: AudioAnalyzer
    ):
        self.job_id = job_id
        self.root_path = root_path
        self.catalog = catalog
        self.analyzer = analyzer
        self.cancelled = False
        
        self.total_files = 0
        self.processed_files = 0
        self.skipped_files = 0
        self.error_files = 0
        self.errors: list[tuple[Path, str]] = []
    
    def cancel(self) -> None:
        """Cancel the scan job."""
        self.cancelled = True
    
    def update_status(self, status: str, error_message: Optional[str] = None) -> None:
        """Update job status in database."""
        cursor = self.catalog.conn.cursor()
        
        if status == "completed" or status == "cancelled" or status == "failed":
            cursor.execute("""
                UPDATE scan_jobs
                SET status = ?,
                    total_files = ?,
                    processed_files = ?,
                    skipped_files = ?,
                    error_files = ?,
                    completed_at = CURRENT_TIMESTAMP,
                    error_message = ?
                WHERE id = ?
            """, (
                status,
                self.total_files,
                self.processed_files,
                self.skipped_files,
                self.error_files,
                error_message,
                self.job_id
            ))
        else:
            cursor.execute("""
                UPDATE scan_jobs
                SET status = ?,
                    total_files = ?,
                    processed_files = ?,
                    skipped_files = ?,
                    error_files = ?
                WHERE id = ?
            """, (
                status,
                self.total_files,
                self.processed_files,
                self.skipped_files,
                self.error_files,
                self.job_id
            ))
        
        self.catalog.conn.commit()


class Scanner:
    """Incremental audio file scanner.
    
    Features:
    - Incremental scanning (skip already-analyzed files)
    - Background job tracking with progress
    - Cancellation support
    - Error logging
    - Progress callbacks
    """
    
    # Supported audio extensions
    AUDIO_EXTENSIONS = {".wav", ".mp3", ".flac", ".aif", ".aiff", ".m4a", ".ogg"}
    
    def __init__(self, catalog: Catalog, analyzer: AudioAnalyzer):
        """Initialize scanner.
        
        Args:
            catalog: Catalog instance
            analyzer: Audio analyzer implementation
        """
        self.catalog = catalog
        self.analyzer = analyzer
    
    def scan(
        self,
        root_path: Path,
        incremental: bool = True,
        full_hash: bool = False,
        progress_callback: Optional[Callable[[int, int, Path], None]] = None
    ) -> ScanJob:
        """Scan directory for audio files.
        
        Args:
            root_path: Root directory to scan
            incremental: If True, skip already-analyzed files
            full_hash: If True, compute SHA-256 hash (slower)
            progress_callback: Optional callback(current, total, path)
            
        Returns:
            ScanJob instance with progress tracking
        """
        # Create scan job record
        cursor = self.catalog.conn.cursor()
        cursor.execute("""
            INSERT INTO scan_jobs (root_path, status)
            VALUES (?, 'running')
        """, (str(root_path),))
        self.catalog.conn.commit()
        job_id = cursor.lastrowid
        
        job = ScanJob(job_id, root_path, self.catalog, self.analyzer)
        
        try:
            # Find all audio files
            audio_files = self._find_audio_files(root_path)
            job.total_files = len(audio_files)
            job.update_status("running")
            
            # Process each file
            for i, file_path in enumerate(audio_files):
                if job.cancelled:
                    job.update_status("cancelled")
                    break
                
                try:
                    # Check if file needs analysis
                    stat = file_path.stat()
                    
                    if incremental and not self.catalog.needs_analysis(file_path, stat.st_mtime):
                        job.skipped_files += 1
                        if progress_callback:
                            progress_callback(i + 1, job.total_files, file_path)
                        continue
                    
                    # Analyze file
                    record = self.analyzer.analyze(file_path, full_hash=full_hash)
                    
                    # Update size and modified from stat
                    record.size = stat.st_size
                    record.modified = stat.st_mtime
                    
                    # Add or update in catalog
                    existing = self.catalog.get_by_path(file_path)
                    if existing:
                        self.catalog.update(record)
                    else:
                        self.catalog.add(record)
                    
                    job.processed_files += 1
                    
                except Exception as exc:
                    job.error_files += 1
                    job.errors.append((file_path, str(exc)))
                
                # Update progress
                if progress_callback:
                    progress_callback(i + 1, job.total_files, file_path)
                
                # Periodic status update (every 10 files)
                if (i + 1) % 10 == 0:
                    job.update_status("running")
            
            # Mark completed
            if not job.cancelled:
                job.update_status("completed")
        
        except Exception as exc:
            job.update_status("failed", str(exc))
        
        return job
    
    def _find_audio_files(self, root_path: Path) -> list[Path]:
        """Recursively find all audio files in directory.
        
        Args:
            root_path: Root directory
            
        Returns:
            List of audio file paths
        """
        audio_files = []
        
        for dirpath, _, filenames in os.walk(root_path):
            for filename in filenames:
                file_path = Path(dirpath) / filename
                if file_path.suffix.lower() in self.AUDIO_EXTENSIONS:
                    audio_files.append(file_path)
        
        return audio_files
    
    def get_job_status(self, job_id: int) -> Optional[dict]:
        """Get scan job status.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job status dict or None if not found
        """
        cursor = self.catalog.conn.cursor()
        cursor.execute("""
            SELECT * FROM scan_jobs WHERE id = ?
        """, (job_id,))
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return {
            "id": row["id"],
            "root_path": row["root_path"],
            "status": row["status"],
            "total_files": row["total_files"],
            "processed_files": row["processed_files"],
            "skipped_files": row["skipped_files"],
            "error_files": row["error_files"],
            "started_at": row["started_at"],
            "completed_at": row["completed_at"],
            "error_message": row["error_message"],
            "progress": (
                row["processed_files"] / row["total_files"] * 100
                if row["total_files"] > 0 else 0
            )
        }
    
    def list_jobs(self, limit: int = 10) -> list[dict]:
        """List recent scan jobs.
        
        Args:
            limit: Maximum jobs to return
            
        Returns:
            List of job status dicts
        """
        cursor = self.catalog.conn.cursor()
        cursor.execute("""
            SELECT * FROM scan_jobs
            ORDER BY started_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        
        return [
            {
                "id": row["id"],
                "root_path": row["root_path"],
                "status": row["status"],
                "total_files": row["total_files"],
                "processed_files": row["processed_files"],
                "skipped_files": row["skipped_files"],
                "error_files": row["error_files"],
                "started_at": row["started_at"],
                "completed_at": row["completed_at"],
                "progress": (
                    row["processed_files"] / row["total_files"] * 100
                    if row["total_files"] > 0 else 0
                )
            }
            for row in rows
        ]
