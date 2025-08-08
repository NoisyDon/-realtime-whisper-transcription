#!/usr/bin/env python3
"""
Quick test to check if AudioWorker thread stops gracefully
"""

import time
import threading
import logging
from realtime_transcription_gui import ApplicationManager, SystemAudioCapture, TranscriptionGUI

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_audio_worker_shutdown():
    print("=== Quick AudioWorker Shutdown Test ===")
    
    try:
        # Create minimal setup to test audio worker
        manager = ApplicationManager()
        audio_capture = SystemAudioCapture(manager)
        
        # Start components
        manager.start()
        print("Started audio capture")
        
        # Run for a short time
        time.sleep(2)
        print("Stopping audio capture...")
        
        # Stop and check if it stops gracefully
        manager.stop()
        print("Stop completed")
        
        return True
        
    except Exception as e:
        print(f"Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_audio_worker_shutdown()
    print(f"Test {'PASSED' if success else 'FAILED'}")