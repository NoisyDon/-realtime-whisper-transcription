#!/usr/bin/env python3
"""
Test script to verify the audio -> chunker -> transcription flow.
"""

import numpy as np
import time
from realtime_transcription_gui import (
    VoiceActivityDetector, SilenceDrivenChunker, WhisperTranscriber
)

def test_audio_flow():
    """Test the complete audio processing flow."""
    print("Testing audio processing flow...")
    
    # Initialize components
    vad = VoiceActivityDetector()
    chunker = SilenceDrivenChunker(vad)
    transcriber = WhisperTranscriber()
    
    print("+ Components initialized")
    
    # Simulate audio frames (like what audio worker would produce)
    sample_rate = 16000
    frame_ms = 30
    frame_size = int(sample_rate * frame_ms / 1000)  # 480 samples per frame
    
    print(f"+ Frame size: {frame_size} samples ({frame_ms}ms)")
    
    # Create test audio: 2 seconds of speech-like audio with silence gap
    speech_frames = []
    
    # Speech segment 1 (500ms)
    for i in range(17):  # 17 frames * 30ms = 510ms
        t = np.linspace(0, frame_ms/1000, frame_size)
        # Mix of frequencies like speech
        audio = np.sin(2 * np.pi * 200 * t) * 0.1  # Base frequency
        audio += np.sin(2 * np.pi * 400 * t) * 0.05  # Harmonic
        audio = audio.astype(np.int16)
        speech_frames.append(audio)
    
    # Silence gap (400ms)
    for i in range(13):  # 13 frames * 30ms = 390ms
        silence = np.zeros(frame_size, dtype=np.int16)
        speech_frames.append(silence)
    
    # Speech segment 2 (500ms) 
    for i in range(17):
        t = np.linspace(0, frame_ms/1000, frame_size)
        audio = np.sin(2 * np.pi * 300 * t) * 0.1  # Different frequency
        audio += np.sin(2 * np.pi * 600 * t) * 0.05
        audio = audio.astype(np.int16)
        speech_frames.append(audio)
    
    print(f"+ Generated {len(speech_frames)} test frames")
    
    # Process frames through chunker
    chunks_found = 0
    transcriptions = []
    
    for i, frame in enumerate(speech_frames):
        chunk = chunker.add_frame(frame)
        
        if chunk is not None:
            chunks_found += 1
            print(f"+ Chunk {chunks_found} generated at frame {i}")
            print(f"  Chunk size: {len(chunk)} samples ({len(chunk)/sample_rate:.2f}s)")
            
            # Test transcription
            start_time = time.time()
            result = transcriber.transcribe_chunk(chunk)
            end_time = time.time()
            
            print(f"  Transcription time: {end_time - start_time:.2f}s")
            print(f"  Result: '{result}'")
            transcriptions.append(result)
    
    # Final summary
    print(f"\n=== Flow Test Results ===")
    print(f"Frames processed: {len(speech_frames)}")
    print(f"Chunks generated: {chunks_found}")
    print(f"Transcriptions: {len(transcriptions)}")
    print(f"Non-empty results: {len([t for t in transcriptions if t.strip()])}")
    
    if chunks_found > 0:
        print("+ Audio flow working - chunks are being generated")
        return True
    else:
        print("- Audio flow broken - no chunks generated")
        return False

def main():
    """Test the audio processing flow."""
    print("Testing real-time audio processing flow...\n")
    
    success = test_audio_flow()
    
    if success:
        print("\n+ Audio processing flow is working")
        print("The GUI should now show transcription output")
    else:
        print("\n- Audio processing flow has issues")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)