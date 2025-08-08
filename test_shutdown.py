#!/usr/bin/env python3
"""
Test script to verify graceful shutdown of AudioWorker thread.
This will start the transcription for a few seconds then stop it.
"""

import time
import threading
import sys
import os
from realtime_transcription_gui import TranscriptionGUI

def test_shutdown():
    print("=== Testing AudioWorker Graceful Shutdown ===")
    
    # Create the GUI application
    app = TranscriptionGUI()
    
    def auto_test():
        """Automatically start and stop transcription to test shutdown."""
        print("Waiting 2 seconds for GUI to initialize...")
        time.sleep(2)
        
        print("Starting transcription...")
        app.start_transcription()
        
        print("Running for 3 seconds...")
        time.sleep(3)
        
        print("Stopping transcription (testing graceful shutdown)...")
        app.stop_transcription()
        
        print("Waiting 1 second to observe shutdown behavior...")
        time.sleep(1)
        
        print("Closing application...")
        app.root.quit()
    
    # Run the test in a separate thread
    test_thread = threading.Thread(target=auto_test, daemon=True)
    test_thread.start()
    
    # Start the GUI main loop
    try:
        app.run()
        print("=== Test completed ===")
        return True
    except Exception as e:
        print(f"Test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_shutdown()
    sys.exit(0 if success else 1)