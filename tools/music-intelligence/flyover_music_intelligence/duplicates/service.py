"""Duplicate detection service — exact and near-duplicates."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from ..models.records import TrackRecord, DuplicateGroup


class DuplicateService:
    """Detects exact and near-duplicate tracks with keeper recommendation.
    
    Current MVP: Exact duplicates via SHA-256 hash (in tools/traktor-library/)
    Phase 4: Near-duplicates via acoustic fingerprints, project-family grouping
    """
    
    def find_exact_duplicates(
        self,
        catalog: list[TrackRecord]
    ) -> list[DuplicateGroup]:
        """Find exact duplicates by SHA-256 hash.
        
        Current MVP implementation in tools/traktor-library/traktor_tool.py.
        """
        raise NotImplementedError(
            "Use tools/traktor-library/traktor_tool.py duplicates command "
            "for MVP exact duplicate detection. "
            "Phase 4: Integrate with catalog and keeper scoring."
        )
    
    def find_near_duplicates(
        self,
        catalog: list[TrackRecord],
        threshold: float = 0.95
    ) -> list[DuplicateGroup]:
        """Find near-duplicates via acoustic fingerprinting.
        
        Phase 4 feature: chromaprint or similar fingerprinting.
        Detects:
        - Lossy vs lossless versions
        - Alternate masters
        - Project-family exports (same source, different bounce settings)
        """
        raise NotImplementedError(
            "Near-duplicate detection via acoustic fingerprints (Phase 4). "
            "Requires chromaprint or similar fingerprinting backend."
        )
    
    def score_keeper(
        self,
        group: DuplicateGroup,
        catalog: list[TrackRecord]
    ) -> tuple[Path, float, str]:
        """Score tracks in a duplicate group and recommend keeper.
        
        Scoring criteria:
        - Metadata completeness (title, artist, album, genre, BPM, key)
        - Cue/grid data (future: from Traktor collection)
        - Bitrate and sample rate (higher = better)
        - Artwork present
        - Recency (newer = better, but not always)
        - Provenance (original > copy)
        
        Returns:
            (keeper_path, score, reason)
        """
        raise NotImplementedError(
            "Keeper scoring (Phase 4). "
            "Current MVP uses basic metadata + modified time. "
            "Future: integrate cue data, bitrate, artwork, provenance."
        )
    
    def create_quarantine_plan(
        self,
        groups: list[DuplicateGroup],
        quarantine_dir: Path
    ) -> dict:
        """Create an approved move plan with undo manifest.
        
        Phase 4 feature: non-destructive quarantine workflow.
        
        Returns:
            Plan dict with: moves, destination, manifest, rollback instructions
        """
        raise NotImplementedError(
            "Quarantine workflow (Phase 4). "
            "Plan-based moves with approval and undo manifest."
        )
