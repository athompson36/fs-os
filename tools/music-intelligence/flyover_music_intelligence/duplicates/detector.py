"""Duplicate detection system for audio files.

Provides three levels of duplicate detection:
1. Exact duplicates: Identical file content (hash-based)
2. Near duplicates: Same audio, different encoding (fingerprint-based)
3. Project families: Related files (stems, edits, versions)
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Literal
from collections import defaultdict

from ..models.records import TrackRecord, DuplicateGroup


@dataclass
class DuplicateMatch:
    """Single duplicate match result.
    
    Attributes:
        track_a: First track
        track_b: Second track
        match_type: Type of duplicate (exact, near, family)
        similarity: Similarity score (0.0-1.0)
        reason: Explanation of match
        confidence: Detection confidence (0.0-1.0)
    """
    track_a: TrackRecord
    track_b: TrackRecord
    match_type: Literal['exact', 'near', 'family']
    similarity: float
    reason: str
    confidence: float = 1.0


class ExactDuplicateDetector:
    """Detect exact duplicates using file hashing.
    
    Exact duplicates are byte-perfect identical files, including:
    - Copies of the same file
    - Different filenames, same content
    - Files from different locations
    """
    
    def __init__(self, hash_algorithm: str = 'sha256'):
        """Initialize exact duplicate detector.
        
        Args:
            hash_algorithm: Hash algorithm to use (sha256, md5)
        """
        self.hash_algorithm = hash_algorithm
    
    def compute_hash(self, file_path: Path, chunk_size: int = 8192) -> str:
        """Compute file hash.
        
        Args:
            file_path: Path to file
            chunk_size: Bytes to read per iteration
            
        Returns:
            Hex digest of file hash
        """
        if self.hash_algorithm == 'sha256':
            hasher = hashlib.sha256()
        elif self.hash_algorithm == 'md5':
            hasher = hashlib.md5()
        else:
            raise ValueError(f"Unsupported hash algorithm: {self.hash_algorithm}")
        
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def find_duplicates(
        self,
        tracks: list[TrackRecord],
        compute_missing: bool = True
    ) -> list[DuplicateGroup]:
        """Find exact duplicate groups.
        
        Args:
            tracks: List of tracks to check
            compute_missing: If True, compute hashes for tracks without them
            
        Returns:
            List of duplicate groups (groups with 2+ tracks)
        """
        # Group by hash
        by_hash: dict[str, list[TrackRecord]] = defaultdict(list)
        
        for track in tracks:
            # Get or compute hash
            if track.file_hash is None and compute_missing:
                if track.path.exists():
                    track.file_hash = self.compute_hash(track.path)
                else:
                    continue
            
            if track.file_hash:
                by_hash[track.file_hash].append(track)
        
        # Create duplicate groups (only groups with 2+ tracks)
        groups = []
        for file_hash, group_tracks in by_hash.items():
            if len(group_tracks) >= 2:
                groups.append(DuplicateGroup(
                    tracks=[t.path for t in group_tracks],
                    similarity=1.0,
                    duplicate_type='exact'
                ))
        
        return groups
    
    def find_pairs(
        self,
        tracks: list[TrackRecord],
        compute_missing: bool = True
    ) -> list[DuplicateMatch]:
        """Find exact duplicate pairs.
        
        Args:
            tracks: List of tracks to check
            compute_missing: If True, compute hashes for tracks without them
            
        Returns:
            List of duplicate matches
        """
        groups = self.find_duplicates(tracks, compute_missing)
        
        matches = []
        for group in groups:
            # Convert paths back to tracks
            path_to_track = {t.path: t for t in tracks}
            group_tracks = [path_to_track[p] for p in group.tracks if p in path_to_track]
            
            # Create pairs from group
            for i, track_a in enumerate(group_tracks):
                for track_b in group_tracks[i+1:]:
                    matches.append(DuplicateMatch(
                        track_a=track_a,
                        track_b=track_b,
                        match_type='exact',
                        similarity=1.0,
                        reason='Identical file hash',
                        confidence=1.0
                    ))
        
        return matches


class NearDuplicateDetector:
    """Detect near duplicates using audio fingerprinting.
    
    Near duplicates are the same audio content but different encodings:
    - Different bitrates (320kbps vs 128kbps)
    - Different formats (MP3 vs FLAC)
    - Different sample rates
    - Re-encoded versions
    """
    
    def __init__(self, similarity_threshold: float = 0.85):
        """Initialize near duplicate detector.
        
        Args:
            similarity_threshold: Minimum similarity for match (0.0-1.0)
        """
        self.similarity_threshold = similarity_threshold
    
    def compute_fingerprint(self, track: TrackRecord) -> Optional[str]:
        """Compute audio fingerprint.
        
        This is a placeholder for actual fingerprinting implementation.
        Real implementation would use:
        - Chromaprint/Acoustid
        - Echoprint
        - Audio hashing algorithms
        
        Args:
            track: Track to fingerprint
            
        Returns:
            Fingerprint string or None
        """
        # Placeholder: Use combination of metadata as proxy
        # Real implementation would analyze actual audio
        if not track.path.exists():
            return None
        
        # Simple proxy fingerprint from metadata
        # In production, this would be actual audio fingerprinting
        fingerprint_data = f"{track.global_bpm or 0:.1f}_{track.key or 'none'}_{int(track.energy * 100)}"
        return hashlib.md5(fingerprint_data.encode()).hexdigest()[:16]
    
    def compare_fingerprints(self, fp_a: str, fp_b: str) -> float:
        """Compare two fingerprints.
        
        Args:
            fp_a: First fingerprint
            fp_b: Second fingerprint
            
        Returns:
            Similarity score (0.0-1.0)
        """
        # Placeholder: Simple string comparison
        # Real implementation would use proper fingerprint comparison
        if fp_a == fp_b:
            return 1.0
        
        # Hamming distance for hex strings
        matches = sum(a == b for a, b in zip(fp_a, fp_b))
        return matches / max(len(fp_a), len(fp_b))
    
    def find_duplicates(
        self,
        tracks: list[TrackRecord],
        compute_missing: bool = True
    ) -> list[DuplicateMatch]:
        """Find near duplicate pairs.
        
        Args:
            tracks: List of tracks to check
            compute_missing: If True, compute fingerprints for tracks without them
            
        Returns:
            List of near duplicate matches
        """
        matches = []
        
        # Compare all pairs
        for i, track_a in enumerate(tracks):
            for track_b in tracks[i+1:]:
                # Skip if same file
                if track_a.path == track_b.path:
                    continue
                
                # Skip if already exact duplicates (same hash)
                if track_a.file_hash and track_b.file_hash:
                    if track_a.file_hash == track_b.file_hash:
                        continue
                
                # Compute or get fingerprints
                fp_a = self.compute_fingerprint(track_a)
                fp_b = self.compute_fingerprint(track_b)
                
                if fp_a is None or fp_b is None:
                    continue
                
                # Compare
                similarity = self.compare_fingerprints(fp_a, fp_b)
                
                if similarity >= self.similarity_threshold:
                    matches.append(DuplicateMatch(
                        track_a=track_a,
                        track_b=track_b,
                        match_type='near',
                        similarity=similarity,
                        reason=f'Audio fingerprint similarity: {similarity:.2%}',
                        confidence=similarity
                    ))
        
        return matches


class ProjectFamilyDetector:
    """Detect project families (stems, edits, versions).
    
    Project families include:
    - Stems and master (kick.wav, bass.wav, master.wav)
    - Edits (radio edit, club mix, extended mix)
    - Versions (original, remix, VIP)
    """
    
    def __init__(self, similarity_threshold: float = 0.7):
        """Initialize project family detector.
        
        Args:
            similarity_threshold: Minimum similarity for family match
        """
        self.similarity_threshold = similarity_threshold
        
        # Common edit/version keywords
        self.edit_keywords = [
            'edit', 'mix', 'version', 'remix', 'vip', 'bootleg',
            'radio', 'club', 'extended', 'original', 'instrumental',
            'acapella', 'dub', 'reprise'
        ]
        
        # Common stem keywords
        self.stem_keywords = [
            'kick', 'bass', 'drums', 'melody', 'vocal', 'synth',
            'lead', 'pad', 'fx', 'master', 'stem', 'track'
        ]
    
    def detect_edit_family(self, track_a: TrackRecord, track_b: TrackRecord) -> Optional[DuplicateMatch]:
        """Detect if tracks are edits/versions of same track.
        
        Args:
            track_a: First track
            track_b: Second track
            
        Returns:
            Match if detected, None otherwise
        """
        # Check title similarity (ignoring edit keywords)
        title_a = self._normalize_title(track_a.title)
        title_b = self._normalize_title(track_b.title)
        
        # Must have similar base title
        if not self._titles_similar(title_a, title_b):
            return None
        
        # Check if both have edit keywords
        has_edit_a = any(kw in track_a.title.lower() for kw in self.edit_keywords)
        has_edit_b = any(kw in track_b.title.lower() for kw in self.edit_keywords)
        
        if has_edit_a or has_edit_b:
            # Check metadata similarity
            similarity = self._compute_metadata_similarity(track_a, track_b)
            
            if similarity >= self.similarity_threshold:
                return DuplicateMatch(
                    track_a=track_a,
                    track_b=track_b,
                    match_type='family',
                    similarity=similarity,
                    reason='Edit/version family',
                    confidence=similarity
                )
        
        return None
    
    def detect_stem_family(self, tracks: list[TrackRecord]) -> list[DuplicateGroup]:
        """Detect stem families by directory and naming.
        
        Args:
            tracks: List of tracks to check
            
        Returns:
            List of stem family groups
        """
        groups = []
        
        # Group by parent directory
        by_dir: dict[Path, list[TrackRecord]] = defaultdict(list)
        for track in tracks:
            by_dir[track.path.parent].append(track)
        
        # Check each directory for stem patterns
        for directory, dir_tracks in by_dir.items():
            if len(dir_tracks) < 2:
                continue
            
            # Check if tracks have stem keywords
            stem_tracks = []
            for track in dir_tracks:
                if any(kw in track.path.stem.lower() for kw in self.stem_keywords):
                    stem_tracks.append(track)
            
            # If multiple stems found, create family
            if len(stem_tracks) >= 2:
                # Check if they have similar metadata (likely same project)
                if self._tracks_related(stem_tracks):
                    groups.append(DuplicateGroup(
                        tracks=[t.path for t in stem_tracks],
                        similarity=0.9,
                        duplicate_type='family'
                    ))
        
        return groups
    
    def find_families(self, tracks: list[TrackRecord]) -> list[DuplicateMatch]:
        """Find all project family relationships.
        
        Args:
            tracks: List of tracks to check
            
        Returns:
            List of family matches
        """
        matches = []
        
        # Check edit families (pairwise)
        for i, track_a in enumerate(tracks):
            for track_b in tracks[i+1:]:
                match = self.detect_edit_family(track_a, track_b)
                if match:
                    matches.append(match)
        
        return matches
    
    def _normalize_title(self, title: str) -> str:
        """Normalize title by removing edit keywords."""
        normalized = title.lower()
        
        # Remove edit keywords and parentheses
        for keyword in self.edit_keywords:
            normalized = normalized.replace(keyword, '')
        
        normalized = normalized.replace('(', '').replace(')', '')
        normalized = normalized.replace('[', '').replace(']', '')
        
        return ' '.join(normalized.split())
    
    def _titles_similar(self, title_a: str, title_b: str, threshold: float = 0.7) -> bool:
        """Check if titles are similar."""
        # Simple word overlap
        words_a = set(title_a.split())
        words_b = set(title_b.split())
        
        if not words_a or not words_b:
            return False
        
        overlap = len(words_a & words_b)
        similarity = overlap / max(len(words_a), len(words_b))
        
        return similarity >= threshold
    
    def _compute_metadata_similarity(self, track_a: TrackRecord, track_b: TrackRecord) -> float:
        """Compute metadata similarity between tracks."""
        score = 0.0
        count = 0
        
        # Artist match
        if track_a.artist and track_b.artist:
            if track_a.artist.lower() == track_b.artist.lower():
                score += 1.0
            count += 1
        
        # BPM similarity
        if track_a.global_bpm and track_b.global_bpm:
            bpm_diff = abs(track_a.global_bpm - track_b.global_bpm)
            if bpm_diff < 2.0:
                score += 1.0
            elif bpm_diff < 5.0:
                score += 0.5
            count += 1
        
        # Key match
        if track_a.key and track_b.key:
            if track_a.key == track_b.key:
                score += 1.0
            count += 1
        
        return score / count if count > 0 else 0.0
    
    def _tracks_related(self, tracks: list[TrackRecord]) -> bool:
        """Check if tracks are likely from same project."""
        if len(tracks) < 2:
            return False
        
        # Check BPM consistency
        bpms = [t.global_bpm for t in tracks if t.global_bpm]
        if len(bpms) >= 2:
            bpm_range = max(bpms) - min(bpms)
            if bpm_range > 5.0:  # Stems should have same BPM
                return False
        
        return True


class DuplicateDetectionService:
    """Main service for comprehensive duplicate detection.
    
    Combines all detection methods:
    - Exact duplicates (hash-based)
    - Near duplicates (fingerprint-based)
    - Project families (metadata/naming-based)
    """
    
    def __init__(
        self,
        detect_exact: bool = True,
        detect_near: bool = True,
        detect_families: bool = True
    ):
        """Initialize duplicate detection service.
        
        Args:
            detect_exact: Enable exact duplicate detection
            detect_near: Enable near duplicate detection
            detect_families: Enable project family detection
        """
        self.detect_exact = detect_exact
        self.detect_near = detect_near
        self.detect_families = detect_families
        
        self.exact_detector = ExactDuplicateDetector()
        self.near_detector = NearDuplicateDetector()
        self.family_detector = ProjectFamilyDetector()
    
    def scan(self, tracks: list[TrackRecord]) -> dict[str, list]:
        """Scan tracks for all types of duplicates.
        
        Args:
            tracks: List of tracks to scan
            
        Returns:
            Dict with 'exact_groups', 'near_matches', 'family_matches'
        """
        results = {
            'exact_groups': [],
            'near_matches': [],
            'family_matches': []
        }
        
        if self.detect_exact:
            results['exact_groups'] = self.exact_detector.find_duplicates(tracks)
        
        if self.detect_near:
            results['near_matches'] = self.near_detector.find_duplicates(tracks)
        
        if self.detect_families:
            results['family_matches'] = self.family_detector.find_families(tracks)
        
        return results
    
    def get_all_duplicates(self, tracks: list[TrackRecord]) -> list[DuplicateMatch]:
        """Get all duplicate matches (exact, near, family).
        
        Args:
            tracks: List of tracks to scan
            
        Returns:
            Combined list of all duplicate matches
        """
        matches = []
        
        # Exact duplicates
        if self.detect_exact:
            exact_matches = self.exact_detector.find_pairs(tracks)
            matches.extend(exact_matches)
        
        # Near duplicates
        if self.detect_near:
            near_matches = self.near_detector.find_duplicates(tracks)
            matches.extend(near_matches)
        
        # Family matches
        if self.detect_families:
            family_matches = self.family_detector.find_families(tracks)
            matches.extend(family_matches)
        
        return matches
