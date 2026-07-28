"""Keeper scoring system for duplicate resolution.

Scores duplicate tracks to determine which should be kept based on:
- Audio quality (bitrate, format, sample rate)
- Metadata completeness (title, artist, album, etc.)
- Performance metrics (play count, rating, cues)
- File organization (naming, location)
"""
from __future__ import annotations

from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Literal
import re

from ..models.records import TrackRecord


@dataclass
class KeeperScore:
    """Complete keeper score with breakdown.
    
    Attributes:
        track: Track being scored
        total_score: Total weighted score (0.0-100.0)
        quality_score: Audio quality score (0-30)
        metadata_score: Metadata completeness score (0-25)
        performance_score: Usage/rating score (0-25)
        organization_score: File organization score (0-20)
        breakdown: Detailed score breakdown
        recommendation: Keep/remove recommendation
    """
    track: TrackRecord
    total_score: float
    quality_score: float
    metadata_score: float
    performance_score: float
    organization_score: float
    breakdown: dict[str, float]
    recommendation: Literal['keep', 'remove', 'review']


class QualityScorer:
    """Score audio quality metrics.
    
    Scores based on:
    - File format (lossless > high-quality lossy > low-quality lossy)
    - Bitrate (for lossy formats)
    - Sample rate
    - File size (as proxy for quality)
    """
    
    # Format quality scores
    FORMAT_SCORES = {
        '.flac': 30,
        '.wav': 30,
        '.aiff': 30,
        '.alac': 30,
        '.ape': 28,
        '.mp3': 20,
        '.m4a': 20,
        '.aac': 18,
        '.ogg': 18,
        '.wma': 15,
    }
    
    # Bitrate thresholds for lossy formats
    BITRATE_EXCELLENT = 320  # kbps
    BITRATE_GOOD = 256
    BITRATE_ACCEPTABLE = 192
    BITRATE_LOW = 128
    
    def score(self, track: TrackRecord) -> tuple[float, dict[str, float]]:
        """Score audio quality (max 30 points).
        
        Args:
            track: Track to score
            
        Returns:
            Tuple of (total_score, breakdown)
        """
        breakdown = {}
        total = 0.0
        
        # Format quality (0-15 points)
        format_score = self._score_format(track)
        breakdown['format'] = format_score
        total += format_score
        
        # Bitrate (0-10 points, for lossy formats)
        bitrate_score = self._score_bitrate(track)
        breakdown['bitrate'] = bitrate_score
        total += bitrate_score
        
        # File size (0-5 points)
        size_score = self._score_size(track)
        breakdown['size'] = size_score
        total += size_score
        
        return total, breakdown
    
    def _score_format(self, track: TrackRecord) -> float:
        """Score file format (0-15 points)."""
        ext = track.path.suffix.lower()
        base_score = self.FORMAT_SCORES.get(ext, 10)
        
        # Scale to 0-15
        return (base_score / 30) * 15
    
    def _score_bitrate(self, track: TrackRecord) -> float:
        """Score bitrate for lossy formats (0-10 points)."""
        ext = track.path.suffix.lower()
        
        # Lossless formats get full points
        if ext in ['.flac', '.wav', '.aiff', '.alac', '.ape']:
            return 10.0
        
        # Try to extract bitrate from filename
        bitrate = self._extract_bitrate_from_filename(track.path)
        
        if bitrate is None:
            # Unknown bitrate for lossy format
            return 5.0
        
        # Score based on bitrate
        if bitrate >= self.BITRATE_EXCELLENT:
            return 10.0
        elif bitrate >= self.BITRATE_GOOD:
            return 8.0
        elif bitrate >= self.BITRATE_ACCEPTABLE:
            return 6.0
        elif bitrate >= self.BITRATE_LOW:
            return 4.0
        else:
            return 2.0
    
    def _score_size(self, track: TrackRecord) -> float:
        """Score file size as quality proxy (0-5 points)."""
        if not track.path.exists():
            return 0.0
        
        size_mb = track.path.stat().st_size / (1024 * 1024)
        
        # Rough thresholds
        if size_mb > 50:  # Very high quality
            return 5.0
        elif size_mb > 20:  # High quality
            return 4.0
        elif size_mb > 10:  # Good quality
            return 3.0
        elif size_mb > 5:  # Acceptable
            return 2.0
        else:  # Low quality
            return 1.0
    
    def _extract_bitrate_from_filename(self, path: Path) -> Optional[int]:
        """Try to extract bitrate from filename."""
        # Look for patterns like 320kbps, 320k, 320, etc.
        stem = path.stem.lower()
        
        # Pattern: 320kbps, 320k, 320
        match = re.search(r'(\d{3})k?b?p?s?', stem)
        if match:
            return int(match.group(1))
        
        return None


class MetadataScorer:
    """Score metadata completeness.
    
    Scores based on:
    - Core metadata (title, artist, album)
    - Extended metadata (genre, year, composer)
    - Analysis metadata (BPM, key)
    - Tag quality (proper casing, no junk)
    """
    
    def score(self, track: TrackRecord) -> tuple[float, dict[str, float]]:
        """Score metadata completeness (max 25 points).
        
        Args:
            track: Track to score
            
        Returns:
            Tuple of (total_score, breakdown)
        """
        breakdown = {}
        total = 0.0
        
        # Core metadata (0-10 points)
        core_score = self._score_core_metadata(track)
        breakdown['core'] = core_score
        total += core_score
        
        # Extended metadata (0-8 points)
        extended_score = self._score_extended_metadata(track)
        breakdown['extended'] = extended_score
        total += extended_score
        
        # Analysis metadata (0-5 points)
        analysis_score = self._score_analysis_metadata(track)
        breakdown['analysis'] = analysis_score
        total += analysis_score
        
        # Tag quality (0-2 points)
        quality_score = self._score_tag_quality(track)
        breakdown['quality'] = quality_score
        total += quality_score
        
        return total, breakdown
    
    def _score_core_metadata(self, track: TrackRecord) -> float:
        """Score core metadata (0-10 points)."""
        score = 0.0
        
        # Title (0-4 points)
        if track.title and len(track.title.strip()) > 0:
            score += 4.0
            # Bonus for not being filename
            if track.title != track.path.stem:
                score += 0.5
        
        # Artist (0-3 points)
        if track.artist and len(track.artist.strip()) > 0:
            score += 3.0
        
        # Album (0-2 points)
        if track.album and len(track.album.strip()) > 0:
            score += 2.0
        
        return min(score, 10.0)
    
    def _score_extended_metadata(self, track: TrackRecord) -> float:
        """Score extended metadata (0-8 points)."""
        score = 0.0
        
        # Genre tags (0-3 points)
        if track.genre_tags and len(track.genre_tags) > 0:
            score += min(len(track.genre_tags), 3)
        
        # Mood tags (0-2 points)
        if track.mood_tags and len(track.mood_tags) > 0:
            score += min(len(track.mood_tags), 2)
        
        # Vibe tags (0-3 points)
        if track.vibe_tags and len(track.vibe_tags) > 0:
            score += min(len(track.vibe_tags), 3)
        
        return min(score, 8.0)
    
    def _score_analysis_metadata(self, track: TrackRecord) -> float:
        """Score analysis metadata (0-5 points)."""
        score = 0.0
        
        # BPM (0-2 points)
        if track.global_bpm and track.global_bpm > 0:
            score += 2.0
        
        # Key (0-2 points)
        if track.key:
            score += 2.0
        
        # Analyzed (0-1 point)
        if track.analyzed_at:
            score += 1.0
        
        return score
    
    def _score_tag_quality(self, track: TrackRecord) -> float:
        """Score tag quality (0-2 points)."""
        score = 2.0
        
        # Penalize common junk patterns
        if track.title:
            title_lower = track.title.lower()
            
            # All caps (annoying)
            if track.title.isupper() and len(track.title) > 5:
                score -= 0.5
            
            # Contains "unknown" or "track"
            if 'unknown' in title_lower or title_lower.startswith('track '):
                score -= 0.5
            
            # Contains file extension
            if any(ext in title_lower for ext in ['.mp3', '.wav', '.flac']):
                score -= 0.5
        
        return max(score, 0.0)


class PerformanceScorer:
    """Score performance metrics (DJ usage).
    
    Scores based on:
    - Play count
    - Rating
    - Cue points
    - Beat grid quality
    """
    
    def score(self, track: TrackRecord) -> tuple[float, dict[str, float]]:
        """Score performance metrics (max 25 points).
        
        Args:
            track: Track to score
            
        Returns:
            Tuple of (total_score, breakdown)
        """
        breakdown = {}
        total = 0.0
        
        # Loop candidates (0-10 points)
        loop_score = self._score_loops(track)
        breakdown['loops'] = loop_score
        total += loop_score
        
        # Tempo map (0-8 points)
        tempo_score = self._score_tempo_map(track)
        breakdown['tempo'] = tempo_score
        total += tempo_score
        
        # Analysis completeness (0-7 points)
        analysis_score = self._score_analysis(track)
        breakdown['analysis'] = analysis_score
        total += analysis_score
        
        return total, breakdown
    
    def _score_loops(self, track: TrackRecord) -> float:
        """Score loop candidates (0-10 points)."""
        if not track.loop_candidates:
            return 0.0
        
        # More loops = more work invested
        count = len(track.loop_candidates)
        
        if count >= 8:
            return 10.0
        elif count >= 5:
            return 8.0
        elif count >= 3:
            return 6.0
        elif count >= 1:
            return 4.0
        else:
            return 0.0
    
    def _score_tempo_map(self, track: TrackRecord) -> float:
        """Score tempo map (0-8 points)."""
        if not track.tempo_map:
            return 0.0
        
        # Dynamic tempo map indicates analysis effort
        point_count = len(track.tempo_map)
        
        if point_count > 10:  # Complex tempo changes
            return 8.0
        elif point_count > 5:
            return 6.0
        elif point_count > 1:
            return 4.0
        else:
            return 2.0
    
    def _score_analysis(self, track: TrackRecord) -> float:
        """Score analysis completeness (0-7 points)."""
        score = 0.0
        
        # BPM analyzed (0-2 points)
        if track.global_bpm:
            score += 2.0
        
        # Key analyzed (0-2 points)
        if track.key:
            score += 2.0
        
        # Energy/brightness analyzed (0-2 points)
        if track.energy > 0.0 or track.brightness > 0.0:
            score += 2.0
        
        # Has analysis timestamp (0-1 point)
        if track.analyzed_at:
            score += 1.0
        
        return score


class OrganizationScorer:
    """Score file organization.
    
    Scores based on:
    - File naming (clean, descriptive)
    - Directory structure (organized vs dumped)
    - Path depth (too deep = disorganized)
    """
    
    def score(self, track: TrackRecord) -> tuple[float, dict[str, float]]:
        """Score file organization (max 20 points).
        
        Args:
            track: Track to score
            
        Returns:
            Tuple of (total_score, breakdown)
        """
        breakdown = {}
        total = 0.0
        
        # Filename quality (0-10 points)
        filename_score = self._score_filename(track)
        breakdown['filename'] = filename_score
        total += filename_score
        
        # Directory structure (0-7 points)
        directory_score = self._score_directory(track)
        breakdown['directory'] = directory_score
        total += directory_score
        
        # Path depth (0-3 points)
        depth_score = self._score_depth(track)
        breakdown['depth'] = depth_score
        total += depth_score
        
        return total, breakdown
    
    def _score_filename(self, track: TrackRecord) -> float:
        """Score filename quality (0-10 points)."""
        score = 10.0
        filename = track.path.stem
        
        # Penalize bad patterns
        
        # All lowercase or all uppercase
        if filename.islower() or filename.isupper():
            if len(filename) > 5:
                score -= 2.0
        
        # Contains excessive numbers
        digit_count = sum(c.isdigit() for c in filename)
        if digit_count > len(filename) / 2:
            score -= 2.0
        
        # Contains underscores instead of spaces
        if '_' in filename and filename.count('_') > 3:
            score -= 1.0
        
        # Very short or very long
        if len(filename) < 5:
            score -= 2.0
        elif len(filename) > 100:
            score -= 1.0
        
        # Contains junk patterns
        junk_patterns = [
            'copy of', 'copy ', '(1)', '(2)', 'untitled',
            'new file', 'download', 'temp', 'tmp'
        ]
        
        filename_lower = filename.lower()
        for pattern in junk_patterns:
            if pattern in filename_lower:
                score -= 3.0
                break
        
        return max(score, 0.0)
    
    def _score_directory(self, track: TrackRecord) -> float:
        """Score directory structure (0-7 points)."""
        score = 7.0
        
        parts = track.path.parts
        
        # Check for organized structure patterns
        organized_keywords = [
            'music', 'library', 'collection', 'dj', 'traktor',
            'artists', 'albums', 'genres', 'playlists'
        ]
        
        parts_lower = [p.lower() for p in parts]
        
        # Bonus for organized keywords
        if any(keyword in ' '.join(parts_lower) for keyword in organized_keywords):
            score = 7.0
        else:
            # Penalty for dump directories
            dump_keywords = ['downloads', 'desktop', 'documents', 'temp', 'tmp', 'new']
            if any(keyword in parts_lower for keyword in dump_keywords):
                score -= 3.0
        
        return max(score, 0.0)
    
    def _score_depth(self, track: TrackRecord) -> float:
        """Score path depth (0-3 points)."""
        depth = len(track.path.parts)
        
        # Ideal depth: 5-8 levels (e.g., /home/user/Music/Artist/Album/track.mp3)
        if 5 <= depth <= 8:
            return 3.0
        elif 4 <= depth <= 9:
            return 2.0
        elif 3 <= depth <= 10:
            return 1.0
        else:
            return 0.0


class KeeperScorer:
    """Main keeper scoring service.
    
    Combines all scoring dimensions to produce a comprehensive keeper score
    for duplicate resolution.
    """
    
    def __init__(
        self,
        quality_weight: float = 0.30,
        metadata_weight: float = 0.25,
        performance_weight: float = 0.25,
        organization_weight: float = 0.20
    ):
        """Initialize keeper scorer.
        
        Args:
            quality_weight: Weight for audio quality (default 0.30)
            metadata_weight: Weight for metadata completeness (default 0.25)
            performance_weight: Weight for performance metrics (default 0.25)
            organization_weight: Weight for file organization (default 0.20)
        """
        self.quality_weight = quality_weight
        self.metadata_weight = metadata_weight
        self.performance_weight = performance_weight
        self.organization_weight = organization_weight
        
        self.quality_scorer = QualityScorer()
        self.metadata_scorer = MetadataScorer()
        self.performance_scorer = PerformanceScorer()
        self.organization_scorer = OrganizationScorer()
    
    def score(self, track: TrackRecord) -> KeeperScore:
        """Score a track for keeper recommendation.
        
        Args:
            track: Track to score
            
        Returns:
            Complete keeper score with breakdown
        """
        # Score each dimension
        quality_score, quality_breakdown = self.quality_scorer.score(track)
        metadata_score, metadata_breakdown = self.metadata_scorer.score(track)
        performance_score, performance_breakdown = self.performance_scorer.score(track)
        organization_score, organization_breakdown = self.organization_scorer.score(track)
        
        # Calculate weighted total (max 100)
        total = (
            quality_score * (self.quality_weight * 100 / 30) +
            metadata_score * (self.metadata_weight * 100 / 25) +
            performance_score * (self.performance_weight * 100 / 25) +
            organization_score * (self.organization_weight * 100 / 20)
        )
        
        # Combine breakdowns
        breakdown = {
            'quality': quality_breakdown,
            'metadata': metadata_breakdown,
            'performance': performance_breakdown,
            'organization': organization_breakdown
        }
        
        # Determine recommendation
        if total >= 70:
            recommendation = 'keep'
        elif total >= 50:
            recommendation = 'review'
        else:
            recommendation = 'remove'
        
        return KeeperScore(
            track=track,
            total_score=total,
            quality_score=quality_score,
            metadata_score=metadata_score,
            performance_score=performance_score,
            organization_score=organization_score,
            breakdown=breakdown,
            recommendation=recommendation
        )
    
    def score_group(self, tracks: list[TrackRecord]) -> list[KeeperScore]:
        """Score a group of duplicate tracks.
        
        Args:
            tracks: List of duplicate tracks
            
        Returns:
            List of keeper scores, sorted by total_score (highest first)
        """
        scores = [self.score(track) for track in tracks]
        return sorted(scores, key=lambda s: s.total_score, reverse=True)
    
    def recommend_keeper(self, tracks: list[TrackRecord]) -> tuple[TrackRecord, list[TrackRecord]]:
        """Recommend which track to keep from duplicate group.
        
        Args:
            tracks: List of duplicate tracks
            
        Returns:
            Tuple of (keeper, duplicates_to_remove)
        """
        if not tracks:
            raise ValueError("Cannot recommend keeper for empty track list")
        
        if len(tracks) == 1:
            return tracks[0], []
        
        scores = self.score_group(tracks)
        
        # Highest score is keeper
        keeper = scores[0].track
        duplicates = [s.track for s in scores[1:]]
        
        return keeper, duplicates
    
    def compare(self, track_a: TrackRecord, track_b: TrackRecord) -> dict:
        """Compare two tracks and recommend which to keep.
        
        Args:
            track_a: First track
            track_b: Second track
            
        Returns:
            Dict with scores, recommendation, and reasons
        """
        score_a = self.score(track_a)
        score_b = self.score(track_b)
        
        winner = track_a if score_a.total_score > score_b.total_score else track_b
        loser = track_b if winner == track_a else track_a
        winner_score = score_a if winner == track_a else score_b
        loser_score = score_b if winner == track_a else score_a
        
        # Determine reasons
        reasons = []
        
        if winner_score.quality_score > loser_score.quality_score + 5:
            reasons.append("Better audio quality")
        
        if winner_score.metadata_score > loser_score.metadata_score + 5:
            reasons.append("More complete metadata")
        
        if winner_score.performance_score > loser_score.performance_score + 5:
            reasons.append("More DJ preparation work")
        
        if winner_score.organization_score > loser_score.organization_score + 3:
            reasons.append("Better file organization")
        
        if not reasons:
            reasons.append("Higher overall score")
        
        return {
            'keep': winner,
            'remove': loser,
            'keep_score': winner_score.total_score,
            'remove_score': loser_score.total_score,
            'score_difference': winner_score.total_score - loser_score.total_score,
            'reasons': reasons,
            'confidence': 'high' if abs(winner_score.total_score - loser_score.total_score) > 20 else 'medium'
        }


def format_keeper_score(score: KeeperScore, verbose: bool = False) -> str:
    """Format keeper score as human-readable text.
    
    Args:
        score: Keeper score to format
        verbose: Include detailed breakdown
        
    Returns:
        Formatted text
    """
    lines = []
    
    lines.append(f"Track: {score.track.path.name}")
    lines.append(f"Total Score: {score.total_score:.1f}/100")
    lines.append(f"Recommendation: {score.recommendation.upper()}")
    lines.append("")
    
    lines.append("Score Breakdown:")
    lines.append(f"  Quality:      {score.quality_score:.1f}/30")
    lines.append(f"  Metadata:     {score.metadata_score:.1f}/25")
    lines.append(f"  Performance:  {score.performance_score:.1f}/25")
    lines.append(f"  Organization: {score.organization_score:.1f}/20")
    
    if verbose:
        lines.append("")
        lines.append("Detailed Breakdown:")
        
        for category, details in score.breakdown.items():
            lines.append(f"  {category.title()}:")
            for key, value in details.items():
                lines.append(f"    {key}: {value:.1f}")
    
    return "\n".join(lines)
