"""Quarantine workflow for safe duplicate removal.

Provides manifest-based quarantine operations with full undo capability:
- Move duplicates to quarantine directory (non-destructive)
- Generate detailed manifest for review and undo
- Restore quarantined files
- Permanent deletion after review period
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, Literal
import hashlib

from ..models.records import TrackRecord


@dataclass
class QuarantineEntry:
    """Single quarantined file entry.
    
    Attributes:
        original_path: Original file location
        quarantine_path: Quarantine location
        reason: Why file was quarantined
        quarantine_date: When file was quarantined
        file_hash: Hash for verification
        file_size: Original file size
        keeper_path: Path to keeper file (if duplicate)
        score: Keeper score (if scored)
        metadata: Additional metadata
    """
    original_path: Path
    quarantine_path: Path
    reason: str
    quarantine_date: str
    file_hash: str
    file_size: int
    keeper_path: Optional[Path] = None
    score: Optional[float] = None
    metadata: dict = field(default_factory=dict)


@dataclass
class QuarantineManifest:
    """Manifest tracking all quarantined files.
    
    Attributes:
        manifest_id: Unique manifest identifier
        created_at: Creation timestamp
        operation: Operation type (duplicate-removal, quality-cleanup, etc.)
        entries: List of quarantine entries
        stats: Summary statistics
        reversible: Whether operation can be undone
    """
    manifest_id: str
    created_at: str
    operation: str
    entries: list[QuarantineEntry]
    stats: dict = field(default_factory=dict)
    reversible: bool = True
    
    def save(self, manifest_path: Path):
        """Save manifest to JSON file."""
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert to dict for JSON serialization
        data = {
            'manifest_id': self.manifest_id,
            'created_at': self.created_at,
            'operation': self.operation,
            'reversible': self.reversible,
            'stats': self.stats,
            'entries': [
                {
                    'original_path': str(e.original_path),
                    'quarantine_path': str(e.quarantine_path),
                    'reason': e.reason,
                    'quarantine_date': e.quarantine_date,
                    'file_hash': e.file_hash,
                    'file_size': e.file_size,
                    'keeper_path': str(e.keeper_path) if e.keeper_path else None,
                    'score': e.score,
                    'metadata': e.metadata
                }
                for e in self.entries
            ]
        }
        
        with open(manifest_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def load(manifest_path: Path) -> QuarantineManifest:
        """Load manifest from JSON file."""
        with open(manifest_path) as f:
            data = json.load(f)
        
        entries = [
            QuarantineEntry(
                original_path=Path(e['original_path']),
                quarantine_path=Path(e['quarantine_path']),
                reason=e['reason'],
                quarantine_date=e['quarantine_date'],
                file_hash=e['file_hash'],
                file_size=e['file_size'],
                keeper_path=Path(e['keeper_path']) if e.get('keeper_path') else None,
                score=e.get('score'),
                metadata=e.get('metadata', {})
            )
            for e in data['entries']
        ]
        
        return QuarantineManifest(
            manifest_id=data['manifest_id'],
            created_at=data['created_at'],
            operation=data['operation'],
            entries=entries,
            stats=data.get('stats', {}),
            reversible=data.get('reversible', True)
        )


class QuarantineManager:
    """Manage quarantine operations for duplicate removal.
    
    Features:
    - Non-destructive file moves (not deletion)
    - Detailed manifest generation
    - Full undo capability
    - Hash verification
    - Batch operations
    """
    
    def __init__(self, quarantine_dir: Path):
        """Initialize quarantine manager.
        
        Args:
            quarantine_dir: Root directory for quarantined files
        """
        self.quarantine_dir = Path(quarantine_dir)
        self.manifests_dir = self.quarantine_dir / "manifests"
        self.files_dir = self.quarantine_dir / "files"
        
        # Create directories
        self.quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.manifests_dir.mkdir(exist_ok=True)
        self.files_dir.mkdir(exist_ok=True)
    
    def quarantine_files(
        self,
        files: list[Path],
        reason: str = "duplicate",
        keeper_paths: Optional[list[Optional[Path]]] = None,
        scores: Optional[list[Optional[float]]] = None,
        operation: str = "duplicate-removal",
        dry_run: bool = False
    ) -> QuarantineManifest:
        """Quarantine multiple files.
        
        Args:
            files: Files to quarantine
            reason: Reason for quarantine
            keeper_paths: Optional keeper paths for each file
            scores: Optional keeper scores for each file
            operation: Operation type
            dry_run: If True, don't actually move files
            
        Returns:
            Quarantine manifest
        """
        # Generate manifest ID
        manifest_id = self._generate_manifest_id()
        
        # Prepare keeper paths and scores
        if keeper_paths is None:
            keeper_paths = [None] * len(files)
        if scores is None:
            scores = [None] * len(files)
        
        entries = []
        total_size = 0
        
        for file_path, keeper_path, score in zip(files, keeper_paths, scores):
            if not file_path.exists():
                continue
            
            # Compute hash
            file_hash = self._compute_hash(file_path)
            file_size = file_path.stat().st_size
            
            # Generate quarantine path (preserve filename)
            quarantine_path = self.files_dir / manifest_id / file_path.name
            
            # Move file to quarantine
            if not dry_run:
                quarantine_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(file_path), str(quarantine_path))
            
            # Create entry
            entry = QuarantineEntry(
                original_path=file_path,
                quarantine_path=quarantine_path,
                reason=reason,
                quarantine_date=datetime.now().isoformat(),
                file_hash=file_hash,
                file_size=file_size,
                keeper_path=keeper_path,
                score=score
            )
            
            entries.append(entry)
            total_size += file_size
        
        # Create manifest
        manifest = QuarantineManifest(
            manifest_id=manifest_id,
            created_at=datetime.now().isoformat(),
            operation=operation,
            entries=entries,
            stats={
                'total_files': len(entries),
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2)
            },
            reversible=True
        )
        
        # Save manifest
        if not dry_run:
            manifest_path = self.manifests_dir / f"{manifest_id}.json"
            manifest.save(manifest_path)
        
        return manifest
    
    def restore_files(
        self,
        manifest_id: str,
        verify_hash: bool = True,
        dry_run: bool = False
    ) -> dict:
        """Restore files from quarantine.
        
        Args:
            manifest_id: Manifest ID to restore
            verify_hash: Verify file hashes before restore
            dry_run: If True, don't actually restore files
            
        Returns:
            Dict with restoration results
        """
        # Load manifest
        manifest_path = self.manifests_dir / f"{manifest_id}.json"
        
        if not manifest_path.exists():
            raise ValueError(f"Manifest not found: {manifest_id}")
        
        manifest = QuarantineManifest.load(manifest_path)
        
        if not manifest.reversible:
            raise ValueError(f"Manifest {manifest_id} is not reversible")
        
        results = {
            'restored': [],
            'failed': [],
            'total': len(manifest.entries)
        }
        
        for entry in manifest.entries:
            try:
                # Check quarantine file exists
                if not entry.quarantine_path.exists():
                    results['failed'].append({
                        'path': entry.original_path,
                        'error': 'Quarantine file not found'
                    })
                    continue
                
                # Verify hash if requested
                if verify_hash:
                    current_hash = self._compute_hash(entry.quarantine_path)
                    if current_hash != entry.file_hash:
                        results['failed'].append({
                            'path': entry.original_path,
                            'error': 'Hash mismatch'
                        })
                        continue
                
                # Check if original location exists
                if entry.original_path.exists():
                    results['failed'].append({
                        'path': entry.original_path,
                        'error': 'Original location already occupied'
                    })
                    continue
                
                # Restore file
                if not dry_run:
                    entry.original_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(entry.quarantine_path), str(entry.original_path))
                
                results['restored'].append(entry.original_path)
            
            except Exception as e:
                results['failed'].append({
                    'path': entry.original_path,
                    'error': str(e)
                })
        
        # Clean up empty quarantine directory
        if not dry_run and len(results['restored']) > 0:
            quarantine_subdir = self.files_dir / manifest_id
            if quarantine_subdir.exists() and not any(quarantine_subdir.iterdir()):
                quarantine_subdir.rmdir()
        
        return results
    
    def delete_quarantine(
        self,
        manifest_id: str,
        permanent: bool = False,
        verify_hash: bool = True
    ) -> dict:
        """Delete quarantined files permanently.
        
        Args:
            manifest_id: Manifest ID to delete
            permanent: Must be True to confirm deletion
            verify_hash: Verify hashes before deletion
            
        Returns:
            Dict with deletion results
        """
        if not permanent:
            raise ValueError("Must set permanent=True to confirm deletion")
        
        # Load manifest
        manifest_path = self.manifests_dir / f"{manifest_id}.json"
        
        if not manifest_path.exists():
            raise ValueError(f"Manifest not found: {manifest_id}")
        
        manifest = QuarantineManifest.load(manifest_path)
        
        results = {
            'deleted': [],
            'failed': [],
            'total': len(manifest.entries)
        }
        
        for entry in manifest.entries:
            try:
                if not entry.quarantine_path.exists():
                    results['failed'].append({
                        'path': entry.quarantine_path,
                        'error': 'File not found'
                    })
                    continue
                
                # Verify hash if requested
                if verify_hash:
                    current_hash = self._compute_hash(entry.quarantine_path)
                    if current_hash != entry.file_hash:
                        results['failed'].append({
                            'path': entry.quarantine_path,
                            'error': 'Hash mismatch'
                        })
                        continue
                
                # Delete file
                entry.quarantine_path.unlink()
                results['deleted'].append(entry.quarantine_path)
            
            except Exception as e:
                results['failed'].append({
                    'path': entry.quarantine_path,
                    'error': str(e)
                })
        
        # Mark manifest as non-reversible
        manifest.reversible = False
        manifest.save(manifest_path)
        
        # Clean up empty directory
        quarantine_subdir = self.files_dir / manifest_id
        if quarantine_subdir.exists() and not any(quarantine_subdir.iterdir()):
            quarantine_subdir.rmdir()
        
        return results
    
    def list_quarantines(self) -> list[QuarantineManifest]:
        """List all quarantine manifests.
        
        Returns:
            List of manifests, newest first
        """
        manifests = []
        
        for manifest_file in self.manifests_dir.glob("*.json"):
            try:
                manifest = QuarantineManifest.load(manifest_file)
                manifests.append(manifest)
            except Exception:
                # Skip invalid manifests
                continue
        
        # Sort by creation date (newest first)
        manifests.sort(key=lambda m: m.created_at, reverse=True)
        
        return manifests
    
    def get_manifest(self, manifest_id: str) -> QuarantineManifest:
        """Get specific manifest.
        
        Args:
            manifest_id: Manifest ID
            
        Returns:
            Quarantine manifest
        """
        manifest_path = self.manifests_dir / f"{manifest_id}.json"
        
        if not manifest_path.exists():
            raise ValueError(f"Manifest not found: {manifest_id}")
        
        return QuarantineManifest.load(manifest_path)
    
    def verify_quarantine(self, manifest_id: str) -> dict:
        """Verify integrity of quarantined files.
        
        Args:
            manifest_id: Manifest ID to verify
            
        Returns:
            Dict with verification results
        """
        manifest = self.get_manifest(manifest_id)
        
        results = {
            'verified': [],
            'missing': [],
            'corrupted': [],
            'total': len(manifest.entries)
        }
        
        for entry in manifest.entries:
            if not entry.quarantine_path.exists():
                results['missing'].append(entry.quarantine_path)
                continue
            
            # Verify hash
            current_hash = self._compute_hash(entry.quarantine_path)
            
            if current_hash != entry.file_hash:
                results['corrupted'].append({
                    'path': entry.quarantine_path,
                    'expected_hash': entry.file_hash,
                    'actual_hash': current_hash
                })
            else:
                results['verified'].append(entry.quarantine_path)
        
        return results
    
    def get_stats(self) -> dict:
        """Get quarantine statistics.
        
        Returns:
            Dict with statistics
        """
        manifests = self.list_quarantines()
        
        total_files = 0
        total_size = 0
        reversible_count = 0
        
        for manifest in manifests:
            total_files += len(manifest.entries)
            total_size += manifest.stats.get('total_size_bytes', 0)
            if manifest.reversible:
                reversible_count += 1
        
        return {
            'total_manifests': len(manifests),
            'total_files': total_files,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'reversible_manifests': reversible_count,
            'permanent_manifests': len(manifests) - reversible_count
        }
    
    def _generate_manifest_id(self) -> str:
        """Generate unique manifest ID."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = hashlib.md5(str(datetime.now().timestamp()).encode()).hexdigest()[:8]
        return f"quarantine_{timestamp}_{random_suffix}"
    
    def _compute_hash(self, file_path: Path, algorithm: str = 'sha256') -> str:
        """Compute file hash.
        
        Args:
            file_path: Path to file
            algorithm: Hash algorithm (sha256, md5)
            
        Returns:
            Hex digest of file hash
        """
        if algorithm == 'sha256':
            hasher = hashlib.sha256()
        elif algorithm == 'md5':
            hasher = hashlib.md5()
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        
        return hasher.hexdigest()


def format_manifest(manifest: QuarantineManifest, verbose: bool = False) -> str:
    """Format manifest as human-readable text.
    
    Args:
        manifest: Manifest to format
        verbose: Include detailed entry information
        
    Returns:
        Formatted text
    """
    lines = []
    
    lines.append(f"Quarantine Manifest: {manifest.manifest_id}")
    lines.append(f"Created: {manifest.created_at}")
    lines.append(f"Operation: {manifest.operation}")
    lines.append(f"Reversible: {manifest.reversible}")
    lines.append("")
    
    lines.append("Statistics:")
    lines.append(f"  Files: {manifest.stats.get('total_files', 0)}")
    lines.append(f"  Total Size: {manifest.stats.get('total_size_mb', 0):.2f} MB")
    lines.append("")
    
    if verbose:
        lines.append("Entries:")
        for i, entry in enumerate(manifest.entries, 1):
            lines.append(f"  {i}. {entry.original_path.name}")
            lines.append(f"     Original: {entry.original_path}")
            lines.append(f"     Quarantine: {entry.quarantine_path}")
            lines.append(f"     Reason: {entry.reason}")
            lines.append(f"     Size: {entry.file_size / (1024 * 1024):.2f} MB")
            
            if entry.keeper_path:
                lines.append(f"     Keeper: {entry.keeper_path}")
            
            if entry.score is not None:
                lines.append(f"     Score: {entry.score:.1f}")
            
            lines.append("")
    else:
        lines.append(f"Files: {len(manifest.entries)} (use verbose=True for details)")
    
    return "\n".join(lines)
