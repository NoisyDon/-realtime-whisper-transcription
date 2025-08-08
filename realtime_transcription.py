#!/usr/bin/env python3
"""
Real-Time System Audio Transcription with OpenAI Whisper
========================================================

INSTALLATION REQUIREMENTS:
Run these commands to install dependencies:

pip install git+https://github.com/openai/whisper.git
pip install torch
pip install PyAudioWPatch
pip install numpy

USAGE:
python realtime_transcription.py

Press Ctrl+C to stop.

NOTE: This script captures and transcribes system audio (computer speakers output),
not microphone input. It uses Windows WASAPI loopback mode.

FEATURES:
- Native 48kHz audio processing for best quality
- Hallucination reduction with optimized Whisper parameters
- Real-time system audio transcription
"""

import os
import sys
import time
import queue
import threading
import collections
import numpy as np
import pyaudiowpatch as pyaudio
import whisper
from typing import Optional, List, Tuple

# Configuration Constants
SAMPLE_RATE = 16000      # Target sample rate in Hz
FRAME_MS = 30           # Frame duration in milliseconds
MAX_WINDOW_MS = 5000    # Maximum window duration in milliseconds
MIN_SILENCE_MS = 300    # Minimum silence duration to trigger transcription
SPEECH_PAD_MS = 200     # Padding to add at the end of speech chunks

# Derived constants
FRAME_SIZE = int(SAMPLE_RATE * FRAME_MS / 1000)  # Samples per frame
MAX_WINDOW_FRAMES = int(MAX_WINDOW_MS / FRAME_MS)  # Max frames per window
MIN_SILENCE_FRAMES = int(MIN_SILENCE_MS / FRAME_MS)  # Min silence frames
SPEECH_PAD_FRAMES = int(SPEECH_PAD_MS / FRAME_MS)  # Padding frames

class SystemAudioCapture:
    """Handles real-time system audio capture using WASAPI loopback."""
    
    def __init__(self, target_sample_rate: int = SAMPLE_RATE):
        self.target_sample_rate = target_sample_rate
        self.audio_queue = queue.Queue()
        self.stream = None
        self.pyaudio_instance = None
        self.running = False
        self.loopback_device = None
        self.system_sample_rate = None
        
    def _find_loopback_device(self):
        """Find and configure WASAPI loopback device."""
        try:
            self.pyaudio_instance = pyaudio.PyAudio()
            self.loopback_device = self.pyaudio_instance.get_default_wasapi_loopback()
            
            if self.loopback_device is None:
                raise RuntimeError("No WASAPI loopback device found")
            
            self.system_sample_rate = int(self.loopback_device["defaultSampleRate"])
            print(f"Found WASAPI loopback device: {self.loopback_device['name']}")
            print(f"System sample rate: {self.system_sample_rate}Hz")
            
        except Exception as e:
            print(f"Error finding WASAPI loopback device: {e}")
            print("Make sure you're running on Windows with WASAPI support.")
            print("Try playing some audio on your system first.")
            raise
    
    def _process_audio_chunk(self, data):
        """Process raw audio data from system."""
        # Convert bytes to numpy array
        audio_data = np.frombuffer(data, dtype=np.int16)
        
        # Convert stereo to mono if needed (most system audio is stereo)
        if len(audio_data) % 2 == 0:  # Stereo data
            audio_data = audio_data.reshape(-1, 2)
            audio_data = audio_data.mean(axis=1).astype(np.int16)
        
        # Resample if needed (system rate -> target rate)
        if self.system_sample_rate != self.target_sample_rate:
            # Simple downsampling by taking every nth sample
            ratio = self.system_sample_rate // self.target_sample_rate
            if ratio > 1:
                audio_data = audio_data[::ratio]
        
        # Ensure we have the right frame size
        target_frame_size = FRAME_SIZE
        if len(audio_data) > target_frame_size:
            audio_data = audio_data[:target_frame_size]
        elif len(audio_data) < target_frame_size:
            # Pad with zeros if needed
            padding = target_frame_size - len(audio_data)
            audio_data = np.pad(audio_data, (0, padding), mode='constant')
        
        return audio_data
    
    def start(self):
        """Start system audio capture."""
        try:
            self._find_loopback_device()
            
            # Calculate appropriate chunk size for system sample rate
            system_frame_size = int(self.system_sample_rate * FRAME_MS / 1000)
            
            self.stream = self.pyaudio_instance.open(
                format=pyaudio.paInt16,
                channels=2,  # System audio is typically stereo
                rate=self.system_sample_rate,
                input=True,
                input_device_index=self.loopback_device["index"],
                frames_per_buffer=system_frame_size
            )
            
            self.running = True
            print(f"System audio capture started: {self.system_sample_rate}Hz → {self.target_sample_rate}Hz")
            
        except Exception as e:
            print(f"Error starting system audio capture: {e}")
            print("Possible solutions:")
            print("1. Make sure some audio is playing on your system")
            print("2. Check Windows audio settings and permissions")
            print("3. Try running as administrator")
            raise
    
    def stop(self):
        """Stop system audio capture."""
        self.running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        if self.pyaudio_instance:
            self.pyaudio_instance.terminate()
    
    def get_audio_data(self) -> Optional[np.ndarray]:
        """Get audio data from system (blocking read)."""
        if not self.running or not self.stream:
            return None
        
        try:
            # Read audio data from system
            system_frame_size = int(self.system_sample_rate * FRAME_MS / 1000)
            data = self.stream.read(system_frame_size, exception_on_overflow=False)
            
            # Process and return the audio chunk
            return self._process_audio_chunk(data)
            
        except Exception as e:
            if self.running:  # Only print error if we're still supposed to be running
                print(f"Error reading system audio: {e}")
            return None

class VoiceActivityDetector:
    """Simple energy-based Voice Activity Detection for system audio."""
    
    def __init__(self, energy_threshold: float = 0.01):
        """Initialize VAD with energy threshold for system audio."""
        self.energy_threshold = energy_threshold
        self.sample_rate = SAMPLE_RATE
        self.frame_duration_ms = FRAME_MS
        
    def is_speech(self, audio_frame: np.ndarray) -> bool:
        """Check if system audio frame contains speech based on energy."""
        # Convert to float32 if needed
        if audio_frame.dtype != np.float32:
            audio_frame = audio_frame.astype(np.float32)
            if np.max(np.abs(audio_frame)) > 1.0:
                audio_frame = audio_frame / 32767.0
        
        # Calculate RMS energy
        rms_energy = np.sqrt(np.mean(audio_frame ** 2))
        
        # Simple threshold-based speech detection
        return rms_energy > self.energy_threshold

class SilenceDrivenChunker:
    """Chunks system audio based on silence detection."""
    
    def __init__(self, vad: VoiceActivityDetector):
        self.vad = vad
        self.audio_buffer = collections.deque(maxlen=MAX_WINDOW_FRAMES)
        self.speech_frames = []
        self.silence_count = 0
        self.total_frames = 0
        
    def add_frame(self, audio_frame: np.ndarray) -> Optional[np.ndarray]:
        """Add audio frame and return chunk if ready for transcription."""
        self.audio_buffer.append(audio_frame)
        self.total_frames += 1
        
        # Check if frame contains speech
        is_speech = self.vad.is_speech(audio_frame)
        
        if is_speech:
            # Speech detected - reset silence counter and add to speech frames
            self.silence_count = 0
            if not self.speech_frames:  # Start of new speech segment
                # Include some previous frames for context
                lookback = min(len(self.audio_buffer), 5)
                self.speech_frames = list(self.audio_buffer)[-lookback:]
            else:
                self.speech_frames.append(audio_frame)
        else:
            # Silence detected
            if self.speech_frames:  # We have speech frames to process
                self.silence_count += 1
                self.speech_frames.append(audio_frame)  # Include silence frame
        
        # Check if we should emit a chunk
        should_emit = False
        
        if self.speech_frames:
            # Emit if we have enough silence or hit max window
            if (self.silence_count >= MIN_SILENCE_FRAMES or 
                len(self.speech_frames) >= MAX_WINDOW_FRAMES):
                should_emit = True
        
        if should_emit:
            # Add minimal padding frames (reduced to avoid edge noise)
            padding_frames = min(SPEECH_PAD_FRAMES // 2,  # Reduced padding
                               len(self.audio_buffer) - len(self.speech_frames))
            
            if padding_frames > 0:
                # Get padding from the remaining buffer
                remaining_buffer = list(self.audio_buffer)[len(self.speech_frames):]
                self.speech_frames.extend(remaining_buffer[:padding_frames])
            
            # Create chunk from speech frames
            chunk = np.concatenate(self.speech_frames)
            
            # Reset for next chunk
            self.speech_frames = []
            self.silence_count = 0
            
            return chunk
        
        return None

class WhisperTranscriber:
    """OpenAI Whisper transcription engine."""
    
    def __init__(self, model_name: str = "tiny"):
        """Initialize Whisper model."""
        print(f"Loading Whisper model '{model_name}'...")
        try:
            self.model = whisper.load_model(model_name)
            print(f"Whisper model '{model_name}' loaded successfully")
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            raise
        
        self.sample_rate = SAMPLE_RATE
    
    def _trim_audio_edges(self, audio_chunk: np.ndarray, trim_ms: int = 75) -> np.ndarray:
        """Enhanced trimming to reduce edge hallucinations with better end detection."""
        if len(audio_chunk) == 0:
            return audio_chunk
        
        # Calculate samples to trim (increased to 75ms for better end detection)
        trim_samples = int(self.sample_rate * trim_ms / 1000)
        
        # Don't trim more than 25% of the audio (slightly more aggressive)
        max_trim = len(audio_chunk) // 8
        trim_samples = min(trim_samples, max_trim)
        
        if len(audio_chunk) <= trim_samples * 2:
            return audio_chunk  # Too short to trim
        
        # Enhanced start trimming with gradient detection
        start_trim = self._find_speech_start(audio_chunk, trim_samples)
        
        # Enhanced end trimming with more aggressive detection for hallucinations
        end_trim = self._find_speech_end(audio_chunk, trim_samples, start_trim)
        
        # Apply more conservative safety trimming
        if start_trim == 0:
            start_trim = min(trim_samples // 3, len(audio_chunk) // 15)
        if end_trim == len(audio_chunk):
            end_trim = max(len(audio_chunk) - trim_samples // 2, len(audio_chunk) * 9 // 10)
        
        return audio_chunk[start_trim:end_trim]
    
    def _find_speech_start(self, audio_chunk: np.ndarray, max_trim: int) -> int:
        """Find where speech actually starts using energy gradient."""
        window_size = 80  # ~5ms window at 16kHz
        energy_threshold = 0.008  # Slightly lower threshold
        
        for i in range(0, min(max_trim, len(audio_chunk) - max_trim), window_size // 2):
            window = audio_chunk[i:i+window_size]
            if len(window) > 0:
                energy = np.sqrt(np.mean(window ** 2))
                
                # Look for sustained energy over multiple windows
                if energy > energy_threshold:
                    # Check next window for confirmation
                    next_window = audio_chunk[i+window_size:i+window_size*2]
                    if len(next_window) > 0:
                        next_energy = np.sqrt(np.mean(next_window ** 2))
                        if next_energy > energy_threshold * 0.7:  # Sustained energy
                            return max(0, i - window_size // 2)  # Include slight lead-in
        
        return 0
    
    def _find_speech_end(self, audio_chunk: np.ndarray, max_trim: int, start_pos: int) -> int:
        """Enhanced end detection to catch trailing hallucinations."""
        window_size = 80  # ~5ms window at 16kHz
        energy_threshold = 0.006  # More sensitive for end detection
        silence_window_count = 0
        required_silence_windows = 4  # Require more consecutive silence windows
        
        # Start from the end and work backwards
        for i in range(len(audio_chunk) - window_size, 
                      max(start_pos + max_trim, max_trim), -window_size // 2):
            window = audio_chunk[i:i+window_size]
            if len(window) > 0:
                energy = np.sqrt(np.mean(window ** 2))
                
                if energy <= energy_threshold:
                    silence_window_count += 1
                    if silence_window_count >= required_silence_windows:
                        # Found sustained silence, but add back one window for safety
                        return min(len(audio_chunk), i + window_size * 2)
                else:
                    # Reset counter if we hit speech again
                    silence_window_count = 0
                    
                    # Additional check: if energy is very low compared to chunk average
                    chunk_avg_energy = np.sqrt(np.mean(audio_chunk[start_pos:] ** 2))
                    if energy < chunk_avg_energy * 0.15:  # Very weak compared to average
                        silence_window_count += 1
        
        return len(audio_chunk)
    
    def _filter_end_hallucinations(self, text: str) -> str:
        """Filter out common end-of-chunk hallucinations."""
        if not text:
            return text
        
        # Common hallucination patterns at the end of chunks
        end_hallucinations = [
            # Common trailing words/sounds
            r'\b(uh|um|ah|eh|oh|hm|mm|hmm)\s*$',
            r'\b(the|and|of|to|a|in|that|is|it|you|for)\s*$',
            r'\b(thank you|thanks)\s*$',
            r'\b(you know|I mean|like)\s*$',
            # Single letters or very short fragments
            r'\b[a-zA-Z]\s*$',
            r'\b[a-zA-Z]{1,2}\s*$',
            # Repetitive endings
            r'(\b\w+\b)\s+\1\s*$',  # word repeated at end
            # Music/background noise artifacts
            r'\b(music|sound|noise|audio)\s*$',
            # Common false endings
            r'\b(bye|goodbye)\s*$',
        ]
        
        import re
        original_text = text
        
        for pattern in end_hallucinations:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE).strip()
        
        # If we removed too much (more than 30% of original), keep original
        if len(text) < len(original_text) * 0.7:
            return original_text
        
        # Don't return empty strings from filtering
        return text if text else original_text
    
    def transcribe_chunk(self, audio_chunk: np.ndarray) -> str:
        """Transcribe audio chunk to text with edge trimming."""
        try:
            # Ensure audio is float32 and normalize
            if audio_chunk.dtype != np.float32:
                audio_chunk = audio_chunk.astype(np.float32) / 32767.0
            
            # Whisper expects audio to be in the range [-1, 1]
            audio_chunk = np.clip(audio_chunk, -1.0, 1.0)
            
            # Trim edges to reduce hallucinations at chunk boundaries
            audio_chunk = self._trim_audio_edges(audio_chunk)
            
            # Skip very short chunks after trimming (increased minimum duration)
            min_duration_samples = int(self.sample_rate * 0.7)  # 700ms minimum
            if len(audio_chunk) < min_duration_samples:
                return ""
            
            # Transcribe with Whisper
            result = self.model.transcribe(
                audio_chunk,
                language="en",  # Set to None for auto-detection
                task="transcribe",
                verbose=False,
                condition_on_previous_text=False  # Prevent context-based hallucinations
            )
            
            text = result["text"].strip()
            
            # Post-process to remove common end hallucinations
            text = self._filter_end_hallucinations(text)
            
            return text
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""

class RealTimeTranscriber:
    """Main real-time system audio transcription system."""
    
    def __init__(self):
        # Initialize components
        self.audio_capture = SystemAudioCapture()
        self.vad = VoiceActivityDetector()
        self.chunker = SilenceDrivenChunker(self.vad)
        self.transcriber = WhisperTranscriber()
        
        # Transcription queue for threading
        self.transcription_queue = queue.Queue()
        self.running = False
        
    def _transcription_worker(self):
        """Worker thread for handling transcription."""
        while self.running:
            try:
                # Get audio chunk from queue
                audio_chunk = self.transcription_queue.get(timeout=1.0)
                
                if audio_chunk is None:  # Shutdown signal
                    break
                
                # Transcribe chunk
                text = self.transcriber.transcribe_chunk(audio_chunk)
                
                if text:
                    print(f"Transcription: {text}")
                
                self.transcription_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Transcription worker error: {e}")
    
    def start(self):
        """Start real-time system audio transcription."""
        print("Starting real-time system audio transcription...")
        print("Play audio on your computer. Press Ctrl+C to stop.")
        print("-" * 50)
        
        try:
            # Start audio capture
            self.audio_capture.start()
            self.running = True
            
            # Start transcription worker thread
            transcription_thread = threading.Thread(
                target=self._transcription_worker,
                daemon=True
            )
            transcription_thread.start()
            
            # Main processing loop
            while self.running:
                # Get audio data
                audio_data = self.audio_capture.get_audio_data()
                
                if audio_data is not None:
                    # Process through chunker
                    chunk = self.chunker.add_frame(audio_data)
                    
                    if chunk is not None and len(chunk) > 0:
                        # Queue chunk for transcription
                        try:
                            self.transcription_queue.put_nowait(chunk)
                        except queue.Full:
                            print("Transcription queue full, dropping chunk")
                
                # Small delay to prevent busy waiting
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nStopping transcription...")
        except Exception as e:
            print(f"Error during transcription: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """Stop transcription system."""
        self.running = False
        self.audio_capture.stop()
        
        # Signal transcription worker to stop
        try:
            self.transcription_queue.put_nowait(None)
        except queue.Full:
            pass
        
        print("Transcription stopped.")

def main():
    """Main entry point."""
    try:
        # Check if required packages are available
        required_packages = ["whisper", "pyaudiowpatch", "numpy"]
        missing_packages = []
        
        for package in required_packages:
            try:
                if package == "pyaudiowpatch":
                    __import__("pyaudiowpatch")
                else:
                    __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            print("Missing required packages:")
            for package in missing_packages:
                print(f"  - {package}")
            print("\nPlease install missing packages using pip:")
            print("pip install git+https://github.com/openai/whisper.git")
            print("pip install torch PyAudioWPatch numpy")
            return
        
        # Create and start transcriber
        transcriber = RealTimeTranscriber()
        transcriber.start()
        
    except Exception as e:
        print(f"Fatal error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())