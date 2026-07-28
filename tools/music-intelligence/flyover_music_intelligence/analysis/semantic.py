"""Semantic analysis: genre, mood, instrumentation classification."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

try:
    import librosa
    import numpy as np
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False

from .interfaces import SemanticAnalyzer
from ..models.records import TrackRecord


class LibrosaSemanticAnalyzer(SemanticAnalyzer):
    """Semantic analyzer using librosa audio features.
    
    Phase 2 implementation using audio features for classification.
    Future enhancement: Use pre-trained models (e.g., MusiCNN, OpenL3).
    
    Classification approach:
    - Genre: Spectral features (centroid, rolloff, contrast)
    - Mood: Energy, valence (brightness vs darkness)
    - Instrumentation: Harmonic-percussive separation, MFCC analysis
    """
    
    def __init__(self, sr: int = 22050):
        """Initialize semantic analyzer.
        
        Args:
            sr: Sample rate for analysis
        """
        if not LIBROSA_AVAILABLE:
            raise ImportError(
                "librosa is required for semantic analysis. "
                "Install with: pip install librosa"
            )
        
        self.sr = sr
    
    def analyze_genre(self, record: TrackRecord) -> list[str]:
        """Predict genre tags from audio features.
        
        Uses spectral features to classify into broad genre categories.
        Future: Replace with pre-trained genre classifier.
        
        Args:
            record: TrackRecord with path
            
        Returns:
            List of genre tags
        """
        try:
            y, sr = librosa.load(str(record.path), sr=self.sr, duration=30)
        except Exception:
            return []
        
        genres = []
        
        # Spectral centroid (brightness)
        centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
        
        # Spectral rolloff (high frequency content)
        rolloff = np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))
        
        # Tempo
        bpm = record.global_bpm or 120.0
        
        # Genre heuristics based on features
        if bpm > 140 and centroid > 2000:
            genres.append("electronic")
            if bpm > 150:
                genres.append("drum-and-bass")
            else:
                genres.append("techno")
        elif 120 <= bpm <= 135 and centroid > 1500:
            genres.append("house")
        elif bpm < 100 and centroid < 1500:
            genres.append("downtempo")
            genres.append("ambient")
        elif 90 <= bpm <= 110:
            genres.append("hip-hop")
        elif 70 <= bpm <= 90:
            genres.append("trip-hop")
        
        # Add generic tags based on energy
        if record.energy and record.energy > 0.7:
            genres.append("high-energy")
        elif record.energy and record.energy < 0.3:
            genres.append("low-energy")
        
        return genres or ["uncategorized"]
    
    def analyze_mood(self, record: TrackRecord) -> list[str]:
        """Predict mood tags from audio features.
        
        Mood is estimated from:
        - Energy (high = energetic, low = calm)
        - Brightness (high = happy, low = dark)
        - Tempo (fast = exciting, slow = relaxed)
        
        Args:
            record: TrackRecord with audio features
            
        Returns:
            List of mood tags
        """
        moods = []
        
        energy = record.energy or 0.5
        brightness = record.brightness or 0.5
        bpm = record.global_bpm or 120.0
        
        # Energy-based moods
        if energy > 0.7:
            moods.append("energetic")
            moods.append("intense")
        elif energy < 0.3:
            moods.append("calm")
            moods.append("relaxed")
        
        # Brightness-based moods
        if brightness > 0.7:
            moods.append("bright")
            moods.append("uplifting")
            if energy > 0.6:
                moods.append("happy")
                moods.append("euphoric")
        elif brightness < 0.3:
            moods.append("dark")
            moods.append("moody")
            if energy > 0.6:
                moods.append("aggressive")
            else:
                moods.append("melancholic")
        
        # Tempo-based moods
        if bpm > 140:
            moods.append("fast-paced")
            moods.append("driving")
        elif bpm < 90:
            moods.append("slow")
            moods.append("atmospheric")
        
        # Danceability
        if record.danceability and record.danceability > 0.7:
            moods.append("groovy")
            moods.append("danceable")
        
        return moods or ["neutral"]
    
    def analyze_instrumentation(self, record: TrackRecord) -> list[str]:
        """Detect instruments from audio features.
        
        Uses MFCC and harmonic-percussive separation.
        Future: Replace with pre-trained instrument classifier.
        
        Args:
            record: TrackRecord with path
            
        Returns:
            List of instrument tags
        """
        try:
            y, sr = librosa.load(str(record.path), sr=self.sr, duration=30)
        except Exception:
            return []
        
        instruments = []
        
        # Harmonic-percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        harmonic_energy = np.sqrt(np.mean(y_harmonic**2))
        percussive_energy = np.sqrt(np.mean(y_percussive**2))
        
        # Detect percussive elements
        if percussive_energy > harmonic_energy * 0.5:
            instruments.append("drums")
            instruments.append("percussion")
        
        # Detect harmonic elements
        if harmonic_energy > percussive_energy * 0.5:
            # Analyze spectral characteristics
            centroid = np.mean(librosa.feature.spectral_centroid(y=y_harmonic, sr=sr))
            
            if centroid > 2000:
                instruments.append("synth")
                instruments.append("pads")
            elif centroid > 1000:
                instruments.append("keys")
                instruments.append("piano")
            else:
                instruments.append("bass")
        
        # Check for vocals (from record if available)
        if record.vocal_instrumental == "vocal":
            instruments.append("vocals")
        elif record.vocal_instrumental == "mixed":
            instruments.append("vocals")
            instruments.append("instrumental")
        
        return instruments or ["unknown"]
    
    def detect_vocal_instrumental(self, record: TrackRecord) -> str:
        """Classify as vocal, instrumental, or mixed.
        
        Uses harmonic-percussive separation and spectral features.
        
        Args:
            record: TrackRecord with path
            
        Returns:
            "vocal", "instrumental", or "mixed"
        """
        try:
            y, sr = librosa.load(str(record.path), sr=self.sr, duration=30)
        except Exception:
            return "unknown"
        
        # Harmonic-percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        # Compute RMS energy ratio
        harmonic_energy = np.sqrt(np.mean(y_harmonic**2))
        percussive_energy = np.sqrt(np.mean(y_percussive**2))
        
        ratio = harmonic_energy / (percussive_energy + 1e-10)
        
        # Analyze spectral centroid of harmonic component
        centroid = np.mean(librosa.feature.spectral_centroid(y=y_harmonic, sr=sr))
        
        # Vocals typically have:
        # - High harmonic energy
        # - Centroid in vocal range (500-3000 Hz)
        # - Higher spectral flatness variability
        
        if ratio > 2.0 and 500 < centroid < 3000:
            return "vocal"
        elif ratio < 1.0:
            return "instrumental"
        else:
            return "mixed"


class EmbeddingSemanticAnalyzer(SemanticAnalyzer):
    """Semantic analyzer using pre-trained embeddings.
    
    Future Phase 2 enhancement: Use pre-trained models.
    
    Potential models:
    - MusiCNN (genre, mood, instrumentation)
    - OpenL3 (general audio embeddings)
    - Essentia models (Essentia Audio Analysis Models)
    - VGGish (Google's audio classifier)
    """
    
    def __init__(self, model_path: Optional[Path] = None):
        """Initialize embedding-based analyzer.
        
        Args:
            model_path: Path to pre-trained model (optional)
        """
        self.model_path = model_path
        raise NotImplementedError(
            "Embedding-based semantic analysis not yet implemented. "
            "Future Phase 2 enhancement: Integrate MusiCNN or OpenL3. "
            "Current implementation: Use LibrosaSemanticAnalyzer for "
            "feature-based genre/mood/instrumentation classification."
        )
    
    def analyze_genre(self, record: TrackRecord) -> list[str]:
        raise NotImplementedError
    
    def analyze_mood(self, record: TrackRecord) -> list[str]:
        raise NotImplementedError
    
    def analyze_instrumentation(self, record: TrackRecord) -> list[str]:
        raise NotImplementedError
    
    def detect_vocal_instrumental(self, record: TrackRecord) -> str:
        raise NotImplementedError
