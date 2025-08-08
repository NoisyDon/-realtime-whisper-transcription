#!/usr/bin/env python3
"""
Debug the chunker and VAD to see why no chunks are generated.
"""

import numpy as np
from realtime_transcription_gui import VoiceActivityDetector, SilenceDrivenChunker

def debug_vad():
    """Debug Voice Activity Detection."""
    print("Debugging Voice Activity Detector...")
    
    vad = VoiceActivityDetector()
    print(f"VAD energy threshold: {vad.energy_threshold}")
    
    # Test with different energy levels
    frame_size = 480  # 30ms at 16kHz
    
    # Test silence
    silence = np.zeros(frame_size, dtype=np.int16)
    silence_speech = vad.is_speech(silence)
    print(f"Silence detected as speech: {silence_speech}")
    
    # Test low energy audio
    low_audio = np.ones(frame_size, dtype=np.int16) * 100  # Very low amplitude
    low_energy = np.sqrt(np.mean((low_audio.astype(np.float32) / 32767.0) ** 2))
    low_speech = vad.is_speech(low_audio)
    print(f"Low audio energy: {low_energy:.6f}, detected as speech: {low_speech}")
    
    # Test medium energy audio
    med_audio = np.ones(frame_size, dtype=np.int16) * 1000  # Medium amplitude
    med_energy = np.sqrt(np.mean((med_audio.astype(np.float32) / 32767.0) ** 2))
    med_speech = vad.is_speech(med_audio)
    print(f"Medium audio energy: {med_energy:.6f}, detected as speech: {med_speech}")
    
    # Test high energy audio
    high_audio = np.ones(frame_size, dtype=np.int16) * 5000  # High amplitude
    high_energy = np.sqrt(np.mean((high_audio.astype(np.float32) / 32767.0) ** 2))
    high_speech = vad.is_speech(high_audio)
    print(f"High audio energy: {high_energy:.6f}, detected as speech: {high_speech}")
    
    # Test sine wave (like speech simulation)
    t = np.linspace(0, 0.03, frame_size)  # 30ms
    sine_audio = (np.sin(2 * np.pi * 400 * t) * 3000).astype(np.int16)
    sine_energy = np.sqrt(np.mean((sine_audio.astype(np.float32) / 32767.0) ** 2))
    sine_speech = vad.is_speech(sine_audio)
    print(f"Sine wave energy: {sine_energy:.6f}, detected as speech: {sine_speech}")
    
    return sine_speech  # Return if at least sine wave is detected

def debug_chunker():
    """Debug the chunker logic."""
    print("\nDebugging Chunker...")
    
    vad = VoiceActivityDetector()
    chunker = SilenceDrivenChunker(vad)
    
    frame_size = 480
    
    # Create stronger audio that should trigger VAD
    print("Testing with stronger audio signals...")
    
    chunks_generated = 0
    
    # Generate 20 frames of strong audio
    for i in range(20):
        t = np.linspace(0, 0.03, frame_size)
        # Make much stronger audio
        audio = (np.sin(2 * np.pi * 400 * t) * 10000).astype(np.int16)
        
        # Check if this frame is detected as speech
        is_speech = vad.is_speech(audio)
        
        chunk = chunker.add_frame(audio)
        
        if i < 5:  # Print details for first few frames
            energy = np.sqrt(np.mean((audio.astype(np.float32) / 32767.0) ** 2))
            print(f"Frame {i}: energy={energy:.6f}, speech={is_speech}, chunk={chunk is not None}")
        
        if chunk is not None:
            chunks_generated += 1
            print(f"Chunk generated at frame {i}!")
    
    # Add some silence frames to trigger chunk emission
    print("Adding silence frames to trigger chunk emission...")
    for i in range(15):  # 15 frames of silence (450ms)
        silence = np.zeros(frame_size, dtype=np.int16)
        chunk = chunker.add_frame(silence)
        if chunk is not None:
            chunks_generated += 1
            print(f"Chunk generated during silence at frame {20+i}!")
    
    print(f"Total chunks generated: {chunks_generated}")
    return chunks_generated > 0

def main():
    """Debug the audio processing components."""
    print("Debugging audio processing components...\n")
    
    vad_working = debug_vad()
    chunker_working = debug_chunker()
    
    print(f"\n=== Debug Results ===")
    print(f"VAD working: {vad_working}")
    print(f"Chunker working: {chunker_working}")
    
    if not vad_working:
        print("\nIssue: VAD threshold too high - audio not detected as speech")
        print("Solution: Lower VAD energy threshold")
    elif not chunker_working:
        print("\nIssue: Chunker not emitting chunks")
        print("Solution: Check chunker logic")
    else:
        print("\nComponents working - issue may be elsewhere")

if __name__ == "__main__":
    main()