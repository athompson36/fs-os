"""Phrase-aware transition suggestions for DJ mixing."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ..models.records import TrackRecord
from ..analysis.advanced import Phrase


@dataclass
class TransitionPoint:
    """A suggested transition point between two tracks."""
    outgoing_track: TrackRecord
    incoming_track: TrackRecord
    outgoing_time: float  # Time in outgoing track (seconds)
    incoming_time: float  # Time in incoming track (seconds)
    transition_type: str  # "phrase_match", "energy_match", "drop", "breakdown"
    score: float  # 0.0 to 1.0
    description: str


class TransitionEngine:
    """Phrase-aware transition suggestion engine.
    
    Phase 2 feature: Suggests optimal transition points based on:
    - Phrase boundaries (chorus to chorus, breakdown to breakdown)
    - Energy curves (smooth energy progression)
    - Spectral overlap (compatible frequency content)
    - Tempo compatibility (with pitch adjustment tolerance)
    """
    
    def suggest_transitions(
        self,
        outgoing: TrackRecord,
        incoming: TrackRecord,
        outgoing_phrases: Optional[list[Phrase]] = None,
        incoming_phrases: Optional[list[Phrase]] = None
    ) -> list[TransitionPoint]:
        """Suggest transition points between two tracks.
        
        Args:
            outgoing: Track to mix out of
            incoming: Track to mix into
            outgoing_phrases: Detected phrases in outgoing track
            incoming_phrases: Detected phrases in incoming track
            
        Returns:
            List of TransitionPoint suggestions, sorted by score
        """
        suggestions = []
        
        # If no phrase data, return basic tempo-based suggestions
        if not outgoing_phrases or not incoming_phrases:
            return self._basic_transition_suggestions(outgoing, incoming)
        
        # Phrase-aware suggestions
        for out_phrase in outgoing_phrases:
            for in_phrase in incoming_phrases:
                # Match compatible phrase types
                compatibility = self._phrase_compatibility(
                    out_phrase.phrase_type,
                    in_phrase.phrase_type
                )
                
                if compatibility > 0:
                    score = compatibility
                    
                    # Adjust score based on energy compatibility
                    if outgoing.energy and incoming.energy:
                        energy_diff = abs(outgoing.energy - incoming.energy)
                        score *= (1.0 - energy_diff * 0.5)
                    
                    # Adjust score based on tempo compatibility
                    if outgoing.global_bpm and incoming.global_bpm:
                        tempo_diff = abs(outgoing.global_bpm - incoming.global_bpm)
                        if tempo_diff < 5:
                            score *= 1.0
                        elif tempo_diff < 10:
                            score *= 0.9
                        else:
                            score *= 0.7
                    
                    suggestion = TransitionPoint(
                        outgoing_track=outgoing,
                        incoming_track=incoming,
                        outgoing_time=out_phrase.start_sec,
                        incoming_time=in_phrase.start_sec,
                        transition_type=f"{out_phrase.phrase_type}_to_{in_phrase.phrase_type}",
                        score=score,
                        description=self._describe_transition(
                            out_phrase.phrase_type,
                            in_phrase.phrase_type,
                            score
                        )
                    )
                    
                    suggestions.append(suggestion)
        
        # Sort by score (highest first)
        suggestions.sort(key=lambda s: s.score, reverse=True)
        
        # Return top 5 suggestions
        return suggestions[:5]
    
    def _phrase_compatibility(self, outgoing_type: str, incoming_type: str) -> float:
        """Calculate compatibility score between phrase types.
        
        Args:
            outgoing_type: Phrase type of outgoing track
            incoming_type: Phrase type of incoming track
            
        Returns:
            Compatibility score (0.0 to 1.0)
        """
        # Compatibility matrix
        compatibility_matrix = {
            # Outgoing -> Incoming
            ("chorus", "chorus"): 1.0,
            ("chorus", "verse"): 0.7,
            ("verse", "chorus"): 0.9,
            ("verse", "verse"): 0.8,
            ("breakdown", "buildup"): 1.0,
            ("buildup", "chorus"): 1.0,
            ("outro", "intro"): 1.0,
            ("outro", "verse"): 0.8,
            ("bridge", "chorus"): 0.9,
            ("chorus", "bridge"): 0.7,
            ("breakdown", "chorus"): 0.8,
            ("buildup", "breakdown"): 0.5,
        }
        
        key = (outgoing_type, incoming_type)
        return compatibility_matrix.get(key, 0.3)  # Default: moderate compatibility
    
    def _describe_transition(
        self,
        outgoing_type: str,
        incoming_type: str,
        score: float
    ) -> str:
        """Generate human-readable transition description.
        
        Args:
            outgoing_type: Phrase type of outgoing track
            incoming_type: Phrase type of incoming track
            score: Compatibility score
            
        Returns:
            Description string
        """
        quality = "Excellent" if score > 0.8 else "Good" if score > 0.6 else "Moderate"
        
        descriptions = {
            ("chorus", "chorus"): f"{quality} phrase match: Chorus to chorus swap for maximum energy continuity",
            ("breakdown", "buildup"): f"{quality} energy progression: Breakdown into buildup creates natural tension",
            ("buildup", "chorus"): f"{quality} drop transition: Peak buildup into incoming chorus for impact",
            ("outro", "intro"): f"{quality} clean transition: Outro fade into intro for smooth changeover",
            ("verse", "chorus"): f"{quality} energy lift: Verse into incoming chorus builds momentum",
        }
        
        key = (outgoing_type, incoming_type)
        return descriptions.get(
            key,
            f"{quality} transition: {outgoing_type.capitalize()} to {incoming_type}"
        )
    
    def _basic_transition_suggestions(
        self,
        outgoing: TrackRecord,
        incoming: TrackRecord
    ) -> list[TransitionPoint]:
        """Generate basic transition suggestions without phrase data.
        
        Falls back to tempo and energy-based suggestions.
        
        Args:
            outgoing: Track to mix out of
            incoming: Track to mix into
            
        Returns:
            List of basic TransitionPoint suggestions
        """
        suggestions = []
        
        # Placeholder: Assume 3-minute tracks
        duration = 180.0
        
        # Suggest transition at 25%, 50%, 75% of outgoing track
        for position, label in [(0.25, "early"), (0.5, "mid"), (0.75, "late")]:
            time = duration * position
            
            score = 0.6  # Moderate score without phrase data
            
            # Adjust based on tempo compatibility
            if outgoing.global_bpm and incoming.global_bpm:
                tempo_diff = abs(outgoing.global_bpm - incoming.global_bpm)
                if tempo_diff < 5:
                    score += 0.2
                elif tempo_diff < 10:
                    score += 0.1
            
            suggestion = TransitionPoint(
                outgoing_track=outgoing,
                incoming_track=incoming,
                outgoing_time=time,
                incoming_time=0.0,  # Start of incoming track
                transition_type=f"{label}_transition",
                score=score,
                description=f"Basic {label}-track transition (no phrase data available)"
            )
            
            suggestions.append(suggestion)
        
        return suggestions
    
    def suggest_spectral_overlap(
        self,
        outgoing: TrackRecord,
        incoming: TrackRecord
    ) -> dict:
        """Analyze spectral overlap for EQ-based transitions.
        
        Phase 2 feature: Suggests EQ settings for smooth frequency transitions.
        
        Args:
            outgoing: Track to mix out of
            incoming: Track to mix into
            
        Returns:
            Dict with suggested EQ settings
        """
        # Placeholder for Phase 2 implementation
        return {
            "spectral_overlap": 0.7,  # 0.0 to 1.0
            "suggested_eq": {
                "outgoing_lowpass": None,  # Hz (None = no filter)
                "incoming_highpass": None,  # Hz (None = no filter)
                "crossover_frequency": 1000,  # Hz
            },
            "notes": "Spectral analysis not yet implemented (Phase 2)"
        }
