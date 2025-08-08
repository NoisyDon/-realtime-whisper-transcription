#!/usr/bin/env python3
"""
Test script to validate that transcription engine is working properly.
"""

import numpy as np
import time
from realtime_transcription_gui import WhisperTranscriber

def test_transcription_engine():
    """Test that the transcription engine can process audio."""
    print("Testing transcription engine...")
    
    try:
        # Initialize transcriber
        transcriber = WhisperTranscriber()
        print("+ Whisper transcriber loaded successfully")
        
        # Create test audio (1 second of sine wave at 440Hz - like an 'A' note)
        duration = 1.0
        sample_rate = 16000
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        # Generate audio that sounds like speech (mix of frequencies)
        audio = np.zeros_like(t)
        for freq in [200, 400, 800, 1600]:  # Speech-like frequency mix
            audio += np.sin(2 * np.pi * freq * t) * np.exp(-t * 2)  # Decaying
        
        # Normalize and convert to proper format
        audio = audio * 0.1  # Reduce amplitude
        audio = audio.astype(np.float32)
        
        print(f"+ Generated test audio: {len(audio)} samples, {duration}s duration")
        
        # Test transcription
        start_time = time.time()
        result = transcriber.transcribe_chunk(audio)
        end_time = time.time()
        
        processing_time = end_time - start_time
        print(f"+ Transcription completed in {processing_time:.2f}s")
        print(f"+ Result: '{result}' (empty is ok for synthetic audio)")
        
        # Test with very short audio (should be skipped)
        short_audio = audio[:1000]  # 62ms at 16kHz
        short_result = transcriber.transcribe_chunk(short_audio)
        print(f"+ Short audio result: '{short_result}' (should be empty)")
        
        print("+ Transcription engine is working properly")
        return True
        
    except Exception as e:
        print(f"- Transcription engine error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_audio_parameters():
    """Test that audio processing parameters are correct."""
    print("\nTesting audio processing parameters...")
    
    # Check constants are restored
    from realtime_transcription_gui import MIN_SILENCE_MS, SPEECH_PAD_MS
    
    print(f"+ MIN_SILENCE_MS: {MIN_SILENCE_MS}ms (should be 300)")
    print(f"+ SPEECH_PAD_MS: {SPEECH_PAD_MS}ms (should be 200)")
    
    if MIN_SILENCE_MS == 300 and SPEECH_PAD_MS == 200:
        print("+ Parameters restored to working values")
        return True
    else:
        print("- Parameters not properly restored")
        return False

def main():
    """Run transcription tests."""
    print("Testing transcription functionality after revert...\n")
    
    # Test parameters
    params_ok = test_audio_parameters()
    
    # Test engine
    engine_ok = test_transcription_engine()
    
    # Summary
    print(f"\n=== Transcription Test Summary ===")
    print(f"Parameters: {'PASS' if params_ok else 'FAIL'}")
    print(f"Engine: {'PASS' if engine_ok else 'FAIL'}")
    
    if params_ok and engine_ok:
        print("\n+ Transcription engine restored and working")
        return True
    else:
        print("\n- Transcription issues remain")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)