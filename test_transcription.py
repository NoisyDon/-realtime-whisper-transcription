#!/usr/bin/env python3
"""
Quick test script to verify transcription fixes.
This will run the CLI version briefly to test if audio detection works.
"""

import sys
import time
import threading
import signal
from realtime_transcription import RealTimeTranscriber

# Enable debug mode for testing
import realtime_transcription
realtime_transcription.DEBUG_MODE = True

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    print("\nTest interrupted by user")
    sys.exit(0)

def test_transcription():
    """Test the transcription system with improved settings."""
    print("=== Transcription Test ===")
    print("This test will run for 30 seconds to check if audio detection works.")
    print("Play some audio (music, YouTube, etc.) to test.")
    print("Press Ctrl+C to stop early.")
    print("-" * 50)
    
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Create transcriber
        transcriber = RealTimeTranscriber()
        
        # Start transcription in a separate thread
        transcription_thread = threading.Thread(
            target=transcriber.start,
            daemon=True
        )
        transcription_thread.start()
        
        # Let it run for 30 seconds
        time.sleep(30)
        
        # Stop transcription
        transcriber.stop()
        print("\nTest completed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = test_transcription()
    sys.exit(0 if success else 1)