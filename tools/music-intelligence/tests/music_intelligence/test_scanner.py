"""Tests for incremental scanner implementation."""
import tempfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from flyover_music_intelligence.library import Catalog, Scanner
from flyover_music_intelligence.models import TrackRecord


class MockAnalyzer:
    """Mock audio analyzer for testing."""
    
    def analyze(self, path: Path, full_hash: bool = False) -> TrackRecord:
        """Return mock track record."""
        return TrackRecord(
            path=path,
            size=1000000,
            modified=1234567890.0,
            global_bpm=128.0,
            key="C major",
            sha256="mock_hash" if full_hash else None
        )


def test_scanner_initialization():
    """Test scanner creation."""
    catalog = Catalog()
    analyzer = MockAnalyzer()
    scanner = Scanner(catalog, analyzer)
    
    assert scanner.catalog == catalog
    assert scanner.analyzer == analyzer
    
    catalog.close()


def test_find_audio_files():
    """Test audio file discovery."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        # Create test files
        (root / "track1.wav").touch()
        (root / "track2.mp3").touch()
        (root / "not_audio.txt").touch()
        (root / "subfolder").mkdir()
        (root / "subfolder" / "track3.flac").touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        audio_files = scanner._find_audio_files(root)
        
        assert len(audio_files) == 3
        assert any(f.name == "track1.wav" for f in audio_files)
        assert any(f.name == "track2.mp3" for f in audio_files)
        assert any(f.name == "track3.flac" for f in audio_files)
        assert not any(f.name == "not_audio.txt" for f in audio_files)
        
        catalog.close()


def test_scan_empty_directory():
    """Test scanning empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        job = scanner.scan(root)
        
        assert job.total_files == 0
        assert job.processed_files == 0
        assert job.skipped_files == 0
        assert job.error_files == 0
        assert catalog.count() == 0
        
        status = scanner.get_job_status(job.job_id)
        assert status["status"] == "completed"
        
        catalog.close()


def test_scan_new_files():
    """Test scanning directory with new files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        # Create test audio files
        (root / "track1.wav").touch()
        (root / "track2.mp3").touch()
        (root / "track3.flac").touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        job = scanner.scan(root, incremental=True)
        
        assert job.total_files == 3
        assert job.processed_files == 3
        assert job.skipped_files == 0
        assert catalog.count() == 3
        
        status = scanner.get_job_status(job.job_id)
        assert status["status"] == "completed"
        assert status["progress"] == 100.0
        
        catalog.close()


def test_scan_incremental_skips_analyzed():
    """Test incremental scan skips already-analyzed files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        # Create test audio files
        track1 = root / "track1.wav"
        track2 = root / "track2.mp3"
        track1.touch()
        track2.touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        # First scan
        job1 = scanner.scan(root, incremental=True)
        assert job1.processed_files == 2
        assert job1.skipped_files == 0
        
        # Second scan (should skip both files)
        job2 = scanner.scan(root, incremental=True)
        assert job2.processed_files == 0
        assert job2.skipped_files == 2
        
        catalog.close()


def test_scan_incremental_reanalyzes_modified():
    """Test incremental scan reanalyzes modified files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        # Create and scan file
        track = root / "track.wav"
        track.touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        job1 = scanner.scan(root, incremental=True)
        assert job1.processed_files == 1
        
        # Modify file (touch updates mtime)
        import time
        time.sleep(0.01)  # Ensure mtime changes
        track.touch()
        
        # Scan again (should reanalyze)
        job2 = scanner.scan(root, incremental=True)
        assert job2.processed_files == 1
        assert job2.skipped_files == 0
        
        catalog.close()


def test_scan_non_incremental():
    """Test non-incremental scan reanalyzes all files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        track = root / "track.wav"
        track.touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        # First scan
        job1 = scanner.scan(root, incremental=False)
        assert job1.processed_files == 1
        
        # Second scan (non-incremental, should reanalyze)
        job2 = scanner.scan(root, incremental=False)
        assert job2.processed_files == 1
        assert job2.skipped_files == 0
        
        catalog.close()


def test_scan_with_progress_callback():
    """Test scan progress callback."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        (root / "track1.wav").touch()
        (root / "track2.mp3").touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        progress_calls = []
        
        def progress_callback(current, total, path):
            progress_calls.append((current, total, path.name))
        
        job = scanner.scan(root, progress_callback=progress_callback)
        
        assert len(progress_calls) == 2
        assert progress_calls[0][0] == 1
        assert progress_calls[0][1] == 2
        assert progress_calls[1][0] == 2
        assert progress_calls[1][1] == 2
        
        catalog.close()


def test_scan_handles_errors_gracefully():
    """Test scan continues after errors."""
    
    class FailingAnalyzer:
        def analyze(self, path: Path, full_hash: bool = False):
            if "fail" in path.name:
                raise ValueError("Simulated analysis error")
            return TrackRecord(path=path, size=1000, modified=1000.0)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        (root / "good.wav").touch()
        (root / "fail.mp3").touch()
        (root / "also_good.flac").touch()
        
        catalog = Catalog()
        analyzer = FailingAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        job = scanner.scan(root)
        
        assert job.processed_files == 2
        assert job.error_files == 1
        assert len(job.errors) == 1
        assert "fail.mp3" in str(job.errors[0][0])
        
        catalog.close()


def test_scan_job_cancellation():
    """Test scan job can be cancelled."""
    
    class SlowAnalyzer:
        def __init__(self):
            self.call_count = 0
        
        def analyze(self, path: Path, full_hash: bool = False):
            self.call_count += 1
            # Cancelled after first call
            return TrackRecord(path=path, size=1000, modified=1000.0)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        
        (root / "track1.wav").touch()
        (root / "track2.mp3").touch()
        (root / "track3.flac").touch()
        
        catalog = Catalog()
        analyzer = SlowAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        # Create job and cancel it immediately
        job = scanner.scan(root)
        job.cancel()  # This won't stop current scan but demonstrates cancellation API
        
        # Job should be marked as cancelled
        assert job.cancelled
        
        catalog.close()


def test_list_scan_jobs():
    """Test listing scan job history."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        (root / "track.wav").touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        # Run multiple scans
        job1 = scanner.scan(root)
        job2 = scanner.scan(root)
        job3 = scanner.scan(root)
        
        # List jobs
        jobs = scanner.list_jobs(limit=10)
        assert len(jobs) == 3
        
        # Jobs should be ordered by most recent first
        assert jobs[0]["id"] == job3.job_id
        assert jobs[1]["id"] == job2.job_id
        assert jobs[2]["id"] == job1.job_id
        
        catalog.close()


def test_get_job_status():
    """Test retrieving job status."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        (root / "track.wav").touch()
        
        catalog = Catalog()
        analyzer = MockAnalyzer()
        scanner = Scanner(catalog, analyzer)
        
        job = scanner.scan(root)
        
        status = scanner.get_job_status(job.job_id)
        assert status is not None
        assert status["id"] == job.job_id
        assert status["root_path"] == str(root)
        assert status["status"] == "completed"
        assert status["total_files"] == 1
        assert status["processed_files"] == 1
        assert status["progress"] == 100.0
        
        # Test non-existent job
        status = scanner.get_job_status(99999)
        assert status is None
        
        catalog.close()
