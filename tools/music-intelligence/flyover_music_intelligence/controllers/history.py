"""Mapping history and rollback system for controller mappings.

This module provides version control for controller mappings:
- Automatic version snapshots on save
- Git-style commit history with messages
- Diff between versions
- Rollback to previous versions
- Branch management for experimental mappings
- Merge conflict detection
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Literal
from difflib import unified_diff

from .models import ControllerMap, ControlBinding


@dataclass
class MappingVersion:
    """Single version in mapping history.
    
    Attributes:
        version_id: Unique version identifier
        timestamp: When version was created
        message: Commit message describing changes
        author: Who created this version
        mapping_data: JSON representation of mapping
        parent_id: Previous version ID
        branch: Branch name
        tags: Optional tags (e.g., 'stable', 'v1.0')
    """
    version_id: str
    timestamp: float
    message: str
    author: str
    mapping_data: dict
    parent_id: Optional[str] = None
    branch: str = "main"
    tags: list[str] = field(default_factory=list)
    
    def get_timestamp_str(self) -> str:
        """Get human-readable timestamp."""
        dt = datetime.fromtimestamp(self.timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class MappingDiff:
    """Differences between two mapping versions.
    
    Attributes:
        added_bindings: Bindings added in new version
        removed_bindings: Bindings removed from old version
        modified_bindings: Bindings that changed
        metadata_changes: Changes to mapping metadata
    """
    added_bindings: list[dict]
    removed_bindings: list[dict]
    modified_bindings: list[tuple[dict, dict]]  # (old, new)
    metadata_changes: dict


class MappingHistory:
    """Version control system for controller mappings.
    
    Provides Git-like version control with commits, branches, and rollback.
    """
    
    def __init__(self, history_dir: Path):
        """Initialize mapping history.
        
        Args:
            history_dir: Directory to store version history
        """
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
        
        self.versions_dir = self.history_dir / "versions"
        self.versions_dir.mkdir(exist_ok=True)
        
        self.index_file = self.history_dir / "index.json"
        self.current_branch = "main"
        
        # Load or initialize index
        self.index = self._load_index()
    
    def _load_index(self) -> dict:
        """Load history index from disk."""
        if self.index_file.exists():
            with open(self.index_file) as f:
                return json.load(f)
        
        index = {
            'versions': [],
            'branches': {'main': None},  # branch -> latest version_id
            'current_branch': 'main',
            'tags': {}  # tag -> version_id
        }
        
        # Save initial index
        with open(self.index_file, 'w') as f:
            json.dump(index, f, indent=2)
        
        return index
    
    def _save_index(self):
        """Save history index to disk."""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def _generate_version_id(self) -> str:
        """Generate unique version ID."""
        import hashlib
        import time
        
        data = f"{time.time()}{len(self.index['versions'])}"
        return hashlib.sha256(data.encode()).hexdigest()[:12]
    
    def commit(
        self,
        mapping: ControllerMap,
        message: str,
        author: str = "user"
    ) -> str:
        """Create new version snapshot.
        
        Args:
            mapping: Controller mapping to commit
            message: Commit message
            author: Author name
            
        Returns:
            Version ID
        """
        # Convert mapping to dict
        mapping_data = self._mapping_to_dict(mapping)
        
        # Get parent version
        parent_id = self.index['branches'].get(self.current_branch)
        
        # Create version
        version_id = self._generate_version_id()
        version = MappingVersion(
            version_id=version_id,
            timestamp=datetime.now().timestamp(),
            message=message,
            author=author,
            mapping_data=mapping_data,
            parent_id=parent_id,
            branch=self.current_branch
        )
        
        # Save version to disk
        version_file = self.versions_dir / f"{version_id}.json"
        with open(version_file, 'w') as f:
            json.dump({
                'version_id': version.version_id,
                'timestamp': version.timestamp,
                'message': version.message,
                'author': version.author,
                'mapping_data': version.mapping_data,
                'parent_id': version.parent_id,
                'branch': version.branch,
                'tags': version.tags
            }, f, indent=2)
        
        # Update index
        self.index['versions'].append(version_id)
        self.index['branches'][self.current_branch] = version_id
        self._save_index()
        
        return version_id
    
    def checkout(self, version_id: str) -> ControllerMap:
        """Load mapping from specific version.
        
        Args:
            version_id: Version to load
            
        Returns:
            Controller mapping
            
        Raises:
            ValueError: If version not found
        """
        version = self._load_version(version_id)
        return self._dict_to_mapping(version.mapping_data)
    
    def rollback(self, steps: int = 1) -> ControllerMap:
        """Rollback to previous version.
        
        Args:
            steps: Number of versions to go back
            
        Returns:
            Previous mapping version
            
        Raises:
            ValueError: If cannot rollback that many steps
        """
        current_version_id = self.index['branches'].get(self.current_branch)
        
        if not current_version_id:
            raise ValueError("No versions on current branch")
        
        # Walk back through history
        version_id = current_version_id
        for _ in range(steps):
            version = self._load_version(version_id)
            if not version.parent_id:
                raise ValueError(f"Cannot rollback {steps} steps, only {_ } available")
            version_id = version.parent_id
        
        return self.checkout(version_id)
    
    def diff(
        self,
        version_a: str,
        version_b: str
    ) -> MappingDiff:
        """Compare two versions.
        
        Args:
            version_a: First version ID
            version_b: Second version ID
            
        Returns:
            Diff between versions
        """
        ver_a = self._load_version(version_a)
        ver_b = self._load_version(version_b)
        
        bindings_a = {self._binding_key(b): b for b in ver_a.mapping_data.get('bindings', [])}
        bindings_b = {self._binding_key(b): b for b in ver_b.mapping_data.get('bindings', [])}
        
        # Find differences
        added = [bindings_b[k] for k in bindings_b.keys() - bindings_a.keys()]
        removed = [bindings_a[k] for k in bindings_a.keys() - bindings_b.keys()]
        
        modified = []
        for key in bindings_a.keys() & bindings_b.keys():
            if bindings_a[key] != bindings_b[key]:
                modified.append((bindings_a[key], bindings_b[key]))
        
        # Check metadata changes
        metadata_changes = {}
        for field in ['name', 'controller', 'version', 'layers']:
            val_a = ver_a.mapping_data.get(field)
            val_b = ver_b.mapping_data.get(field)
            if val_a != val_b:
                metadata_changes[field] = {'old': val_a, 'new': val_b}
        
        return MappingDiff(
            added_bindings=added,
            removed_bindings=removed,
            modified_bindings=modified,
            metadata_changes=metadata_changes
        )
    
    def log(
        self,
        limit: int = 10,
        branch: Optional[str] = None
    ) -> list[MappingVersion]:
        """Get commit history.
        
        Args:
            limit: Maximum number of versions to return
            branch: Specific branch (None = current branch)
            
        Returns:
            List of versions, newest first
        """
        if branch is None:
            branch = self.current_branch
        
        current_version_id = self.index['branches'].get(branch)
        
        if not current_version_id:
            return []
        
        # Walk history
        versions = []
        version_id = current_version_id
        
        while version_id and len(versions) < limit:
            version = self._load_version(version_id)
            versions.append(version)
            version_id = version.parent_id
        
        return versions
    
    def create_branch(self, branch_name: str, from_version: Optional[str] = None):
        """Create new branch.
        
        Args:
            branch_name: Name for new branch
            from_version: Version to branch from (None = current)
            
        Raises:
            ValueError: If branch already exists
        """
        if branch_name in self.index['branches']:
            raise ValueError(f"Branch '{branch_name}' already exists")
        
        if from_version is None:
            from_version = self.index['branches'].get(self.current_branch)
        
        self.index['branches'][branch_name] = from_version
        self._save_index()
    
    def switch_branch(self, branch_name: str):
        """Switch to different branch.
        
        Args:
            branch_name: Branch to switch to
            
        Raises:
            ValueError: If branch doesn't exist
        """
        if branch_name not in self.index['branches']:
            raise ValueError(f"Branch '{branch_name}' does not exist")
        
        self.current_branch = branch_name
        self.index['current_branch'] = branch_name
        self._save_index()
    
    def list_branches(self) -> dict[str, Optional[str]]:
        """List all branches.
        
        Returns:
            Dict of branch name -> latest version ID
        """
        return self.index['branches'].copy()
    
    def tag(self, version_id: str, tag_name: str):
        """Tag a specific version.
        
        Args:
            version_id: Version to tag
            tag_name: Tag name (e.g., 'v1.0', 'stable')
            
        Raises:
            ValueError: If tag already exists
        """
        if tag_name in self.index['tags']:
            raise ValueError(f"Tag '{tag_name}' already exists")
        
        self.index['tags'][tag_name] = version_id
        
        # Also add to version
        version = self._load_version(version_id)
        if tag_name not in version.tags:
            version.tags.append(tag_name)
            
            version_file = self.versions_dir / f"{version_id}.json"
            with open(version_file, 'w') as f:
                json.dump({
                    'version_id': version.version_id,
                    'timestamp': version.timestamp,
                    'message': version.message,
                    'author': version.author,
                    'mapping_data': version.mapping_data,
                    'parent_id': version.parent_id,
                    'branch': version.branch,
                    'tags': version.tags
                }, f, indent=2)
        
        self._save_index()
    
    def get_tag(self, tag_name: str) -> str:
        """Get version ID for tag.
        
        Args:
            tag_name: Tag name
            
        Returns:
            Version ID
            
        Raises:
            ValueError: If tag not found
        """
        if tag_name not in self.index['tags']:
            raise ValueError(f"Tag '{tag_name}' not found")
        
        return self.index['tags'][tag_name]
    
    def export_backup(self, output_dir: Path) -> Path:
        """Export complete history as backup.
        
        Args:
            output_dir: Directory for backup
            
        Returns:
            Path to backup archive
        """
        import tarfile
        from datetime import datetime
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_path = output_dir / f"mapping_history_{timestamp}.tar.gz"
        
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(self.history_dir, arcname="mapping_history")
        
        return archive_path
    
    def _load_version(self, version_id: str) -> MappingVersion:
        """Load version from disk."""
        version_file = self.versions_dir / f"{version_id}.json"
        
        if not version_file.exists():
            raise ValueError(f"Version '{version_id}' not found")
        
        with open(version_file) as f:
            data = json.load(f)
        
        return MappingVersion(**data)
    
    def _mapping_to_dict(self, mapping: ControllerMap) -> dict:
        """Convert ControllerMap to dict."""
        return {
            'name': mapping.name,
            'controller': mapping.controller,
            'version': mapping.version,
            'traktor_version': mapping.traktor_version,
            'layers': mapping.layers,
            'bindings': [
                {
                    'control': b.control,
                    'gesture': b.gesture,
                    'command': b.command,
                    'interaction': b.interaction,
                    'condition': b.condition,
                    'value': b.value,
                    'sensitivity': b.sensitivity,
                    'acceleration': b.acceleration
                }
                for b in mapping.bindings
            ],
            'notes': mapping.notes
        }
    
    def _dict_to_mapping(self, data: dict) -> ControllerMap:
        """Convert dict to ControllerMap."""
        mapping = ControllerMap(
            name=data['name'],
            controller=data['controller'],
            version=data['version'],
            traktor_version=data.get('traktor_version', '3.11'),
            layers=data.get('layers', ['default']),
            notes=data.get('notes', '')
        )
        
        for binding_data in data.get('bindings', []):
            binding = ControlBinding(
                control=binding_data['control'],
                gesture=binding_data['gesture'],
                command=binding_data['command'],
                interaction=binding_data['interaction'],
                condition=binding_data.get('condition'),
                value=binding_data.get('value'),
                sensitivity=binding_data.get('sensitivity'),
                acceleration=binding_data.get('acceleration')
            )
            mapping.add_binding(binding)
        
        return mapping
    
    def _binding_key(self, binding_dict: dict) -> tuple:
        """Generate unique key for binding comparison."""
        return (
            binding_dict['control'],
            binding_dict['gesture'],
            binding_dict.get('condition')
        )


def format_diff(diff: MappingDiff) -> str:
    """Format diff as human-readable text.
    
    Args:
        diff: Mapping diff
        
    Returns:
        Formatted diff text
    """
    lines = []
    
    if diff.metadata_changes:
        lines.append("Metadata Changes:")
        for field, change in diff.metadata_changes.items():
            lines.append(f"  {field}: {change['old']} -> {change['new']}")
        lines.append("")
    
    if diff.added_bindings:
        lines.append(f"Added Bindings ({len(diff.added_bindings)}):")
        for binding in diff.added_bindings:
            lines.append(f"  + {binding['control']} ({binding['gesture']}) -> {binding['command']}")
        lines.append("")
    
    if diff.removed_bindings:
        lines.append(f"Removed Bindings ({len(diff.removed_bindings)}):")
        for binding in diff.removed_bindings:
            lines.append(f"  - {binding['control']} ({binding['gesture']}) -> {binding['command']}")
        lines.append("")
    
    if diff.modified_bindings:
        lines.append(f"Modified Bindings ({len(diff.modified_bindings)}):")
        for old, new in diff.modified_bindings:
            lines.append(f"  ~ {old['control']} ({old['gesture']})")
            lines.append(f"    Command: {old['command']} -> {new['command']}")
            if old.get('condition') != new.get('condition'):
                lines.append(f"    Condition: {old.get('condition')} -> {new.get('condition')}")
        lines.append("")
    
    return "\n".join(lines)


def format_log(versions: list[MappingVersion]) -> str:
    """Format version log as human-readable text.
    
    Args:
        versions: List of versions
        
    Returns:
        Formatted log text
    """
    lines = []
    
    for version in versions:
        lines.append(f"commit {version.version_id}")
        lines.append(f"Branch: {version.branch}")
        lines.append(f"Author: {version.author}")
        lines.append(f"Date:   {version.get_timestamp_str()}")
        
        if version.tags:
            lines.append(f"Tags:   {', '.join(version.tags)}")
        
        lines.append("")
        lines.append(f"    {version.message}")
        lines.append("")
    
    return "\n".join(lines)
