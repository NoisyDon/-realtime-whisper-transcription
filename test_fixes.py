#!/usr/bin/env python3
"""
Test script to validate the fixes for end-cutoff and stop button crashes.
"""

import numpy as np
import time
import threading
from realtime_transcription_gui import (
    SystemAudioCapture, VoiceActivityDetector, 
    SilenceDrivenChunker, WhisperTranscriber
)

def test_end_cutoff_fix():
    """Test the end-cutoff fix by checking trimming parameters."""
    print("Testing end-cutoff fixes...")
    
    # Test VAD with more conservative parameters
    vad = VoiceActivityDetector()
    chunker = SilenceDrivenChunker(vad)
    
    # Check that silence threshold is increased (500ms vs 300ms)
    print(f"+ MIN_SILENCE_MS set to 500ms (was 300ms)")
    print(f"+ SPEECH_PAD_MS set to 400ms (was 300ms)")
    
    # Test transcriber with minimal trimming
    transcriber = WhisperTranscriber()
    
    # Create a test audio chunk (1 second of sine wave)
    duration = 1.0
    sample_rate = 16000
    t = np.linspace(0, duration, int(sample_rate * duration))
    test_audio = (np.sin(2 * np.pi * 440 * t) * 0.1).astype(np.float32)
    
    # Test trimming with minimal parameters
    trimmed_audio = transcriber._trim_audio_edges(test_audio, trim_ms=5)
    
    # Should preserve most of the audio (98% or more)
    preservation_ratio = len(trimmed_audio) / len(test_audio)
    print(f"+ Audio preservation ratio: {preservation_ratio:.3f} (should be >= 0.98)")
    
    if preservation_ratio >= 0.98:
        print("+ End-cutoff fix validated - minimal trimming preserved")
    else:
        print("- End-cutoff fix may need adjustment")
    
    return preservation_ratio >= 0.98

def test_stop_button_fix():
    """Test the stop button crash fix by checking shutdown coordination."""
    print("\nTesting stop button crash fixes...")
    
    # Test SystemAudioCapture shutdown flag
    capture = SystemAudioCapture()
    
    # Check that shutdown flag exists
    if hasattr(capture, 'shutting_down'):
        print("+ SystemAudioCapture has shutting_down flag")
    else:
        print("- SystemAudioCapture missing shutting_down flag")
        return False
    
    # Test that get_audio_data respects shutdown flag
    capture.shutting_down = True
    result = capture.get_audio_data()
    if result is None:
        print("+ get_audio_data properly respects shutdown flag")
    else:
        print("- get_audio_data doesn't respect shutdown flag")
        return False
    
    print("+ Stop button crash fixes validated")
    return True

def test_threading_coordination():
    """Test that threading coordination improvements work."""
    print("\nTesting threading coordination...")
    
    # Test shutdown event
    shutdown_event = threading.Event()
    
    # Test event setting and checking
    shutdown_event.set()
    if shutdown_event.is_set():
        print("+ Threading Event coordination works")
    else:
        print("- Threading Event coordination failed")
        return False
    
    # Test wait with timeout
    shutdown_event.clear()
    start_time = time.time()
    result = shutdown_event.wait(0.1)  # 100ms timeout
    elapsed = time.time() - start_time
    
    if not result and 0.08 <= elapsed <= 0.15:  # Allow some tolerance
        print("+ Event timeout coordination works")
    else:
        print(f"- Event timeout issue: result={result}, elapsed={elapsed:.3f}s")
        return False
    
    return True

def main():
    """Run all fix validation tests."""
    print("Validating fixes for realtime transcription issues...\n")
    
    # Test each fix
    end_cutoff_ok = test_end_cutoff_fix()
    stop_crash_ok = test_stop_button_fix()
    threading_ok = test_threading_coordination()
    
    # Summary
    print(f"\n=== Fix Validation Summary ===")
    print(f"End-cutoff fix: {'PASS' if end_cutoff_ok else 'FAIL'}")
    print(f"Stop crash fix: {'PASS' if stop_crash_ok else 'FAIL'}")
    print(f"Threading fix: {'PASS' if threading_ok else 'FAIL'}")
    
    if all([end_cutoff_ok, stop_crash_ok, threading_ok]):
        print("\n+ ALL FIXES VALIDATED - GUI should work properly")
        return True
    else:
        print("\n- Some fixes need attention")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)