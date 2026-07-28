"""Audio capture system for microphone and computer audio output.

Captures audio from:
- Microphone input (for voice, singing, playing instruments)
- Computer audio output (for analyzing playback, DAW output)
- Simultaneous capture for performance analysis

Supports real-time analysis and recording.
"""
from __future__ import annotations

import numpy as np
import sounddevice as sd
import soundfile as sf
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, Callable
import threading
import queue


@dataclass
class AudioStream:
    """Audio stream configuration.
    
    Attributes:
        device_name: Audio device name
        sample_rate: Sample rate (Hz)
        channels: Number of channels
        dtype: Audio data type
        block_size: Buffer size in frames
    """
    device_name: str
    sample_rate: int = 44100
    channels: int = 2
    dtype: str = 'float32'
    block_size: int = 2048


@dataclass
class AudioCapture:
    """Captured audio data.
    
    Attributes:
        audio_data: Audio samples
        sample_rate: Sample rate
        timestamp: Capture timestamp
        duration: Duration in seconds
        source: Source (microphone, output, both)
        metadata: Additional metadata
    """
    audio_data: np.ndarray
    sample_rate: int
    timestamp: str
    duration: float
    source: str
    metadata: dict = field(default_factory=dict)
    
    def save(self, filepath: Path):
        """Save audio to file."""
        sf.write(str(filepath), self.audio_data, self.sample_rate)
    
    @staticmethod
    def load(filepath: Path) -> AudioCapture:
        """Load audio from file."""
        audio_data, sample_rate = sf.read(str(filepath))
        
        return AudioCapture(
            audio_data=audio_data,
            sample_rate=sample_rate,
            timestamp=datetime.now().isoformat(),
            duration=len(audio_data) / sample_rate,
            source='file'
        )


class AudioCaptureEngine:
    """Engine for capturing and analyzing audio in real-time."""
    
    def __init__(self):
        """Initialize audio capture engine."""
        self.is_capturing = False
        self.audio_queue = queue.Queue()
        self.analysis_callback = None
        self.stream = None
        
        # Get available devices
        self.devices = self._list_devices()
    
    def _list_devices(self) -> dict:
        """List available audio devices.
        
        Returns:
            Dict of input and output devices
        """
        devices = {
            'input': [],
            'output': [],
            'loopback': []
        }
        
        for i, device in enumerate(sd.query_devices()):
            device_info = {
                'index': i,
                'name': device['name'],
                'channels': device['max_input_channels'],
                'sample_rate': device['default_samplerate']
            }
            
            if device['max_input_channels'] > 0:
                devices['input'].append(device_info)
            
            if device['max_output_channels'] > 0:
                devices['output'].append(device_info)
            
            # Check for loopback devices (for capturing computer audio)
            if 'stereo mix' in device['name'].lower() or \
               'loopback' in device['name'].lower() or \
               'wave out' in device['name'].lower():
                devices['loopback'].append(device_info)
        
        return devices
    
    def start_capture(
        self,
        source: str = 'microphone',
        device_index: Optional[int] = None,
        callback: Optional[Callable] = None,
        save_to: Optional[Path] = None
    ) -> bool:
        """Start audio capture.
        
        Args:
            source: 'microphone', 'output', or 'both'
            device_index: Specific device index
            callback: Analysis callback function
            save_to: Optional path to save recording
            
        Returns:
            True if capture started successfully
        """
        if self.is_capturing:
            return False
        
        self.analysis_callback = callback
        self.captured_audio = []
        self.save_path = save_to
        
        # Determine device
        if device_index is None:
            if source == 'microphone':
                device_index = sd.default.device[0]  # Default input
            elif source == 'output':
                # Try to find loopback device
                if self.devices['loopback']:
                    device_index = self.devices['loopback'][0]['index']
                else:
                    raise ValueError("No loopback device found for output capture")
        
        # Start stream
        try:
            self.stream = sd.InputStream(
                device=device_index,
                channels=2,
                samplerate=44100,
                callback=self._audio_callback,
                blocksize=2048
            )
            
            self.stream.start()
            self.is_capturing = True
            
            return True
        
        except Exception as e:
            print(f"Failed to start capture: {e}")
            return False
    
    def stop_capture(self) -> Optional[AudioCapture]:
        """Stop audio capture.
        
        Returns:
            AudioCapture object if audio was recorded
        """
        if not self.is_capturing:
            return None
        
        self.is_capturing = False
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        
        # Create AudioCapture from recorded data
        if self.captured_audio:
            audio_data = np.concatenate(self.captured_audio, axis=0)
            
            capture = AudioCapture(
                audio_data=audio_data,
                sample_rate=44100,
                timestamp=datetime.now().isoformat(),
                duration=len(audio_data) / 44100,
                source='capture'
            )
            
            # Save if requested
            if self.save_path:
                capture.save(self.save_path)
            
            return capture
        
        return None
    
    def _audio_callback(self, indata, frames, time, status):
        """Callback for audio stream."""
        if status:
            print(f"Audio callback status: {status}")
        
        # Store audio data
        self.captured_audio.append(indata.copy())
        
        # Call analysis callback if provided
        if self.analysis_callback:
            try:
                self.analysis_callback(indata, frames, time)
            except Exception as e:
                print(f"Analysis callback error: {e}")
    
    def get_device_info(self, source: str = 'microphone') -> list:
        """Get available devices for source.
        
        Args:
            source: 'microphone', 'output', or 'both'
            
        Returns:
            List of device info dicts
        """
        if source == 'microphone':
            return self.devices['input']
        elif source == 'output':
            return self.devices['loopback']
        else:
            return self.devices['input'] + self.devices['loopback']


class RealTimeAnalyzer:
    """Real-time audio analysis for performance feedback."""
    
    def __init__(self):
        """Initialize analyzer."""
        self.analysis_results = []
    
    def analyze_chunk(self, audio_chunk: np.ndarray, sample_rate: int) -> dict:
        """Analyze audio chunk in real-time.
        
        Args:
            audio_chunk: Audio data
            sample_rate: Sample rate
            
        Returns:
            Analysis results
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'rms': self._calculate_rms(audio_chunk),
            'peak': self._calculate_peak(audio_chunk),
            'pitch': self._estimate_pitch(audio_chunk, sample_rate),
            'is_clipping': self._detect_clipping(audio_chunk),
            'silence_detected': self._detect_silence(audio_chunk)
        }
        
        self.analysis_results.append(results)
        
        return results
    
    def _calculate_rms(self, audio: np.ndarray) -> float:
        """Calculate RMS level."""
        return float(np.sqrt(np.mean(audio**2)))
    
    def _calculate_peak(self, audio: np.ndarray) -> float:
        """Calculate peak level."""
        return float(np.max(np.abs(audio)))
    
    def _estimate_pitch(self, audio: np.ndarray, sample_rate: int) -> Optional[float]:
        """Estimate fundamental frequency (simple autocorrelation).
        
        Args:
            audio: Audio data
            sample_rate: Sample rate
            
        Returns:
            Estimated frequency in Hz, or None
        """
        # Simplified pitch detection
        # In production, use librosa or similar
        
        if len(audio) < 1024:
            return None
        
        # Convert to mono if stereo
        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)
        
        # Basic autocorrelation
        try:
            autocorr = np.correlate(audio, audio, mode='full')
            autocorr = autocorr[len(autocorr)//2:]
            
            # Find first peak
            min_period = int(sample_rate / 1000)  # 1000 Hz max
            max_period = int(sample_rate / 50)    # 50 Hz min
            
            if max_period < len(autocorr):
                peak_index = np.argmax(autocorr[min_period:max_period]) + min_period
                
                if peak_index > 0:
                    frequency = sample_rate / peak_index
                    return float(frequency)
        except:
            pass
        
        return None
    
    def _detect_clipping(self, audio: np.ndarray, threshold: float = 0.99) -> bool:
        """Detect clipping."""
        return bool(np.max(np.abs(audio)) > threshold)
    
    def _detect_silence(self, audio: np.ndarray, threshold: float = 0.01) -> bool:
        """Detect silence."""
        return bool(self._calculate_rms(audio) < threshold)
    
    def get_session_summary(self) -> dict:
        """Get summary of analysis session.
        
        Returns:
            Session statistics
        """
        if not self.analysis_results:
            return {}
        
        rms_values = [r['rms'] for r in self.analysis_results]
        peak_values = [r['peak'] for r in self.analysis_results]
        pitches = [r['pitch'] for r in self.analysis_results if r['pitch']]
        
        clipping_count = sum(1 for r in self.analysis_results if r['is_clipping'])
        silence_count = sum(1 for r in self.analysis_results if r['silence_detected'])
        
        summary = {
            'total_chunks': len(self.analysis_results),
            'avg_rms': float(np.mean(rms_values)),
            'max_peak': float(np.max(peak_values)),
            'clipping_detected': clipping_count > 0,
            'clipping_count': clipping_count,
            'silence_count': silence_count,
            'duration_seconds': len(self.analysis_results) * 2048 / 44100
        }
        
        if pitches:
            summary['avg_pitch'] = float(np.mean(pitches))
            summary['pitch_range'] = (float(np.min(pitches)), float(np.max(pitches)))
        
        return summary


def test_audio_devices():
    """Test function to list available audio devices."""
    engine = AudioCaptureEngine()
    
    print("=== Available Audio Devices ===\n")
    
    print("Microphone Inputs:")
    for device in engine.devices['input']:
        print(f"  [{device['index']}] {device['name']}")
        print(f"      Channels: {device['channels']}, Sample Rate: {device['sample_rate']}")
    
    print("\nComputer Audio Output (Loopback):")
    if engine.devices['loopback']:
        for device in engine.devices['loopback']:
            print(f"  [{device['index']}] {device['name']}")
            print(f"      Channels: {device['channels']}, Sample Rate: {device['sample_rate']}")
    else:
        print("  No loopback devices found")
        print("  Note: You may need to enable 'Stereo Mix' in Windows Sound settings")
        print("        or use tools like BlackHole/Loopback on macOS")
    
    return engine


if __name__ == "__main__":
    test_audio_devices()
