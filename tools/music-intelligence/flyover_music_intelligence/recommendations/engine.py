"""Mix compatibility engine — tempo, key, energy, vibe matching."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..models.records import TrackRecord


@dataclass
class Recommendation:
    """A recommended track pairing with compatibility score and explanation."""
    target_track: TrackRecord
    candidate_track: TrackRecord
    score: float  # 0.0 to 1.0
    reasons: list[str] = field(default_factory=list)
    transition_suggestions: list[str] = field(default_factory=list)
    loop_candidates: list[dict] = field(default_factory=list)


class MixEngine:
    """Calculates track compatibility for DJ mixing.
    
    Current MVP implementation in tools/traktor-library/traktor_tool.py.
    Future: add phrase-aware transitions, energy curve matching, spectral overlap.
    
    Example:
        engine = MixEngine()
        recommendations = engine.recommend(target_track, catalog, limit=10)
    """
    
    def __init__(
        self,
        tempo_weight: float = 0.35,
        key_weight: float = 0.25,
        energy_weight: float = 0.15,
        brightness_weight: float = 0.10,
        danceability_weight: float = 0.15
    ):
        self.tempo_weight = tempo_weight
        self.key_weight = key_weight
        self.energy_weight = energy_weight
        self.brightness_weight = brightness_weight
        self.danceability_weight = danceability_weight
    
    def compatibility(
        self,
        track_a: TrackRecord,
        track_b: TrackRecord
    ) -> tuple[float, list[str]]:
        """Calculate compatibility score between two tracks.
        
        Args:
            track_a: First track
            track_b: Second track
            
        Returns:
            (score, reasons) where score is 0.0 to 1.0
        """
        score = 0.0
        reasons = []
        
        # Tempo compatibility (handle half/double-time)
        if track_a.global_bpm and track_b.global_bpm:
            diff = min(
                abs(track_a.global_bpm - track_b.global_bpm),
                abs(track_a.global_bpm * 2 - track_b.global_bpm),
                abs(track_a.global_bpm - track_b.global_bpm * 2)
            )
            tempo_score = max(0, 1 - diff / 16)
            score += self.tempo_weight * tempo_score
            reasons.append(f"Tempo difference: {diff:.1f} BPM-equivalent")
        
        # Key compatibility (same key or harmonic neighbors)
        if track_a.key and track_b.key:
            key_a = track_a.key.split()[0]  # Extract root note
            key_b = track_b.key.split()[0]
            key_score = 1.0 if key_a == key_b else 0.55
            score += self.key_weight * key_score
            reasons.append("Same tonal center" if key_a == key_b else "Potential harmonic neighbor")
        
        # Energy, brightness, danceability similarity
        for field, weight in [
            ("energy", self.energy_weight),
            ("brightness", self.brightness_weight),
            ("danceability", self.danceability_weight)
        ]:
            val_a = getattr(track_a, field)
            val_b = getattr(track_b, field)
            if val_a is not None and val_b is not None:
                score += weight * (1 - abs(val_a - val_b))
        
        # Shared vibe tags
        shared_vibe = set(track_a.vibe) & set(track_b.vibe)
        if shared_vibe:
            reasons.append(f"Shared vibe: {', '.join(sorted(shared_vibe))}")
        
        return round(min(score, 1.0), 3), reasons
    
    def recommend(
        self,
        target: TrackRecord,
        catalog: list[TrackRecord],
        limit: int = 12
    ) -> list[Recommendation]:
        """Find compatible tracks from catalog.
        
        Args:
            target: Track to find matches for
            catalog: List of candidate tracks
            limit: Maximum recommendations to return
            
        Returns:
            List of Recommendation objects, sorted by score (highest first)
        """
        recommendations = []
        
        for candidate in catalog:
            if candidate.path == target.path:
                continue
            
            score, reasons = self.compatibility(target, candidate)
            
            # Extract loop candidates flagged for review
            loops = [
                {
                    "start_sec": lc.start_sec,
                    "end_sec": lc.end_sec,
                    "beats": lc.beats,
                    "score": lc.score
                }
                for lc in candidate.loop_candidates
                if lc.flag_for_review
            ]
            
            rec = Recommendation(
                target_track=target,
                candidate_track=candidate,
                score=score,
                reasons=reasons,
                loop_candidates=loops
            )
            
            recommendations.append(rec)
        
        # Sort by score (highest first) and return top N
        recommendations.sort(key=lambda r: r.score, reverse=True)
        return recommendations[:limit]
    
    def suggest_transitions(self, rec: Recommendation) -> list[str]:
        """Suggest transition techniques based on track characteristics.
        
        Future implementation: phrase-aware suggestions, energy curve analysis,
        spectral overlap detection, intro/outro clean detection.
        
        Args:
            rec: Recommendation object
            
        Returns:
            List of transition suggestions
        """
        suggestions = []
        
        # This is a scaffold for future phrase-aware transitions
        suggestions.append("Phrase-aware transition detection not yet implemented")
        suggestions.append("MVP: Use mix compatibility score and loop candidates")
        
        return suggestions
