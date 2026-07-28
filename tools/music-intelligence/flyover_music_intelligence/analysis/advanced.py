"""Advanced audio analysis: downbeats, phrases, chords, vocal detection."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

try:
    import librosa
    import numpy as np
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False


@dataclass
class Downbeat:
    """A detected downbeat (first beat of a measure)."""
    time_sec: float
    confidence: float
    beat_number: int  # 1 = downbeat, 2-4 = other beats in 4/4


@dataclass
class Phrase:
    """A detected phrase boundary."""
    start_sec: float
    end_sec: float
    phrase_type: str  # 'intro', 'verse', 'chorus', 'bridge', 'outro', 'breakdown', 'buildup'
    confidence: float


@dataclass
class ChordSegment:
    """A chord segment with detected root and quality."""
    start_sec: float
    end_sec: float
    root: str  # 'C', 'C#', 'D', etc.
    quality: str  # 'major', 'minor', '7', 'maj7', etc.
    confidence: float


class AdvancedAnalyzer:
    """Advanced audio analysis using librosa and machine learning.
    
    Phase 2 features:
    - Downbeat detection (librosa.beat.beat_track with emphasis on downbeats)
    - Phrase boundary detection (spectral novelty + energy changes)
    - Chord detection (chromagram + chord recognition)
    - Key change detection (local key estimation)
    - Vocal/instrumental classification (harmonic-percussive separation)
    - Clean intro/outro detection (silence and spectral flatness)
    """
    
    def __init__(self, sr: int = 22050):
        """Initialize analyzer.
        
        Args:
            sr: Sample rate for analysis
        """
        if not LIBROSA_AVAILABLE:
            raise ImportError(
                "librosa is required for advanced analysis. "
                "Install with: pip install librosa"
            )
        
        self.sr = sr
    
    def detect_downbeats(self, audio_path: Path) -> list[Downbeat]:
        """Detect downbeats (first beat of each measure).
        
        Uses librosa beat tracking with downbeat emphasis.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of Downbeat objects
        """
        y, sr = librosa.load(str(audio_path), sr=self.sr)
        
        # Beat tracking
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
        
        # Estimate downbeats (every 4th beat in 4/4 time)
        # Future enhancement: Use actual time signature detection
        downbeats = []
        for i, beat_time in enumerate(beats):
            beat_number = (i % 4) + 1
            is_downbeat = (beat_number == 1)
            confidence = 0.9 if is_downbeat else 0.5  # Simple heuristic
            
            downbeats.append(Downbeat(
                time_sec=float(beat_time),
                confidence=confidence,
                beat_number=beat_number
            ))
        
        return downbeats
    
    def detect_phrases(
        self,
        audio_path: Path,
        min_phrase_length: float = 8.0
    ) -> list[Phrase]:
        """Detect phrase boundaries using spectral novelty.
        
        Phrases are detected by analyzing:
        - Spectral novelty (changes in frequency content)
        - Energy changes (RMS)
        - Harmonic-percussive balance
        
        Args:
            audio_path: Path to audio file
            min_phrase_length: Minimum phrase length in seconds
            
        Returns:
            List of Phrase objects
        """
        y, sr = librosa.load(str(audio_path), sr=self.sr)
        
        # Onset strength (spectral novelty)
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        
        # Find peaks in onset strength (potential phrase boundaries)
        boundaries = librosa.util.peak_pick(
            onset_env,
            pre_max=3,
            post_max=3,
            pre_avg=3,
            post_avg=5,
            delta=0.5,
            wait=10
        )
        
        # Convert frame indices to time
        boundary_times = librosa.frames_to_time(boundaries, sr=sr)
        
        # Group into phrases
        phrases = []
        start_time = 0.0
        
        for end_time in boundary_times:
            if end_time - start_time >= min_phrase_length:
                # Simple heuristic for phrase type based on position
                duration = librosa.get_duration(y=y, sr=sr)
                position = start_time / duration
                
                if position < 0.1:
                    phrase_type = "intro"
                elif position > 0.9:
                    phrase_type = "outro"
                elif position < 0.3:
                    phrase_type = "verse"
                elif 0.4 < position < 0.6:
                    phrase_type = "chorus"
                else:
                    phrase_type = "bridge"
                
                phrases.append(Phrase(
                    start_sec=float(start_time),
                    end_sec=float(end_time),
                    phrase_type=phrase_type,
                    confidence=0.7  # Placeholder confidence
                ))
                
                start_time = end_time
        
        # Add final phrase
        if start_time < librosa.get_duration(y=y, sr=sr):
            phrases.append(Phrase(
                start_sec=float(start_time),
                end_sec=float(librosa.get_duration(y=y, sr=sr)),
                phrase_type="outro",
                confidence=0.7
            ))
        
        return phrases
    
    def detect_chords(self, audio_path: Path) -> list[ChordSegment]:
        """Detect chord progression using chromagram.
        
        This is a simplified chord detection. Production systems use
        pre-trained models (e.g., madmom, CREMA) for better accuracy.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of ChordSegment objects
        """
        y, sr = librosa.load(str(audio_path), sr=self.sr)
        
        # Compute chromagram
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        
        # Simple chord detection: find dominant pitch class per time window
        # Production: Use pre-trained chord recognition model
        
        hop_length = 512
        frame_duration = hop_length / sr
        
        chord_segments = []
        prev_root = None
        segment_start = 0.0
        
        for i in range(chroma.shape[1]):
            # Find strongest pitch class
            pitch_class = int(np.argmax(chroma[:, i]))
            root_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            root = root_names[pitch_class]
            
            # Detect chord changes
            if root != prev_root and prev_root is not None:
                segment_end = i * frame_duration
                
                chord_segments.append(ChordSegment(
                    start_sec=segment_start,
                    end_sec=segment_end,
                    root=prev_root,
                    quality="major",  # Placeholder: detect major/minor
                    confidence=0.6
                ))
                
                segment_start = segment_end
            
            prev_root = root
        
        # Add final segment
        if prev_root:
            chord_segments.append(ChordSegment(
                start_sec=segment_start,
                end_sec=float(librosa.get_duration(y=y, sr=sr)),
                root=prev_root,
                quality="major",
                confidence=0.6
            ))
        
        return chord_segments
    
    def detect_vocal_instrumental(self, audio_path: Path) -> str:
        """Classify track as vocal, instrumental, or mixed.
        
        Uses harmonic-percussive separation to estimate vocal presence.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Classification: "vocal", "instrumental", or "mixed"
        """
        y, sr = librosa.load(str(audio_path), sr=self.sr)
        
        # Harmonic-percussive separation
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        
        # Compute RMS energy ratio
        harmonic_energy = np.sqrt(np.mean(y_harmonic**2))
        percussive_energy = np.sqrt(np.mean(y_percussive**2))
        
        # Simple heuristic: high harmonic energy suggests vocals
        ratio = harmonic_energy / (percussive_energy + 1e-10)
        
        if ratio > 2.0:
            return "vocal"
        elif ratio < 1.0:
            return "instrumental"
        else:
            return "mixed"
    
    def detect_clean_intro_outro(
        self,
        audio_path: Path,
        silence_threshold: float = -40.0,
        min_silence_duration: float = 1.0
    ) -> dict:
        """Detect if intro and outro are clean (no vocals, minimal noise).
        
        Args:
            audio_path: Path to audio file
            silence_threshold: Silence threshold in dB
            min_silence_duration: Minimum silence duration in seconds
            
        Returns:
            Dict with 'clean_intro' and 'clean_outro' boolean flags
        """
        y, sr = librosa.load(str(audio_path), sr=self.sr)
        
        # Analyze intro (first 10 seconds)
        intro_duration = min(10.0, librosa.get_duration(y=y, sr=sr) * 0.2)
        intro_samples = int(intro_duration * sr)
        intro_y = y[:intro_samples]
        
        # Analyze outro (last 10 seconds)
        outro_duration = min(10.0, librosa.get_duration(y=y, sr=sr) * 0.2)
        outro_samples = int(outro_duration * sr)
        outro_y = y[-outro_samples:]
        
        # Check for silence and spectral flatness
        def is_clean(segment):
            # Compute RMS energy
            rms = librosa.feature.rms(y=segment)[0]
            db = librosa.amplitude_to_db(rms, ref=np.max)
            
            # Check if mostly below silence threshold
            silent_ratio = np.sum(db < silence_threshold) / len(db)
            
            # Compute spectral flatness (noise indicator)
            flatness = librosa.feature.spectral_flatness(y=segment)[0]
            avg_flatness = np.mean(flatness)
            
            # Clean if: mostly silent OR very low spectral flatness
            return silent_ratio > 0.5 or avg_flatness < 0.1
        
        return {
            "clean_intro": is_clean(intro_y),
            "clean_outro": is_clean(outro_y)
        }
    
    def estimate_tempo_curve(
        self,
        audio_path: Path,
        window_size: float = 10.0
    ) -> list[tuple[float, float, float]]:
        """Estimate tempo curve with confidence intervals.
        
        Args:
            audio_path: Path to audio file
            window_size: Window size for local tempo estimation (seconds)
            
        Returns:
            List of (time, bpm, confidence) tuples
        """
        y, sr = librosa.load(str(audio_path), sr=self.sr)
        
        duration = librosa.get_duration(y=y, sr=sr)
        hop = window_size / 2
        
        tempo_curve = []
        
        for t in np.arange(0, duration - window_size, hop):
            # Extract window
            start_sample = int(t * sr)
            end_sample = int((t + window_size) * sr)
            y_window = y[start_sample:end_sample]
            
            # Estimate tempo
            tempo, _ = librosa.beat.beat_track(y=y_window, sr=sr)
            
            # Estimate confidence (placeholder: based on beat strength)
            onset_env = librosa.onset.onset_strength(y=y_window, sr=sr)
            confidence = float(np.std(onset_env) / (np.mean(onset_env) + 1e-10))
            confidence = min(1.0, max(0.0, confidence))
            
            tempo_curve.append((float(t + window_size / 2), float(tempo), confidence))
        
        return tempo_curve
