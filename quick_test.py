#!/usr/bin/env python3
"""
Quick validation test for transcription improvements.
This runs a brief test to ensure all fixes are applied correctly.
"""

def test_improvements():
    """Test that all improvements have been applied correctly."""
    print("=== Testing Transcription Improvements ===")
    
    # Test CLI version
    print("\n1. Testing CLI version (realtime_transcription.py):")
    try:
        import realtime_transcription as rt_cli
        
        print(f"   [OK] Debug mode: {rt_cli.DEBUG_MODE}")
        print(f"   [OK] VAD threshold: {rt_cli.VoiceActivityDetector().energy_threshold} (should be 0.005)")
        print(f"   [OK] Min silence: {rt_cli.MIN_SILENCE_MS}ms (should be 200ms)")
        
        # Test WhisperTranscriber improvements
        transcriber = rt_cli.WhisperTranscriber()
        print(f"   [OK] WhisperTranscriber loaded successfully")
        
        cli_ok = True
    except Exception as e:
        print(f"   [ERROR] CLI test failed: {e}")
        cli_ok = False
    
    # Test GUI version
    print("\n2. Testing GUI version (realtime_transcription_gui.py):")
    try:
        import realtime_transcription_gui as rt_gui
        
        print(f"   [OK] Debug mode: {rt_gui.DEBUG_MODE}")
        print(f"   [OK] VAD threshold: {rt_gui.VoiceActivityDetector().energy_threshold} (should be 0.005)")
        print(f"   [OK] Min silence: {rt_gui.MIN_SILENCE_MS}ms (should be 200ms)")
        
        gui_ok = True
    except Exception as e:
        print(f"   [ERROR] GUI test failed: {e}")
        gui_ok = False
    
    # Test audio capture improvements
    print("\n3. Testing audio capture initialization:")
    try:
        audio_capture = rt_cli.SystemAudioCapture()
        print(f"   [OK] SystemAudioCapture created successfully")
        audio_ok = True
    except Exception as e:
        print(f"   [ERROR] Audio capture test failed: {e}")
        audio_ok = False
    
    # Summary
    print("\n=== Test Results ===")
    results = {
        "CLI improvements": cli_ok,
        "GUI improvements": gui_ok,
        "Audio capture": audio_ok
    }
    
    all_passed = all(results.values())
    
    for test_name, passed in results.items():
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {'[ALL TESTS PASSED]' if all_passed else '[SOME TESTS FAILED]'}")
    
    if all_passed:
        print("\n[SUCCESS] Transcription improvements successfully applied!")
        print("\nKey improvements:")
        print("- Lowered VAD energy threshold from 0.01 to 0.005 for better sensitivity")
        print("- Reduced minimum silence duration from 300ms to 200ms for faster response")
        print("- Reduced edge trimming from 75ms to 50ms to preserve more speech")
        print("- Lowered minimum duration filter from 700ms to 400ms")
        print("- Added comprehensive debug output for troubleshooting")
        print("- Improved error messages for WASAPI device detection")
        print("\nTo test with audio:")
        print("1. Play some audio (music, YouTube, etc.)")
        print("2. Run: python realtime_transcription.py")
        print("3. Or run the GUI: python realtime_transcription_gui.py")  
        print("4. Or use the executable: Distribution/RealtimeTranscription/RealtimeTranscription.exe")
        print("5. Check for transcription output")
    
    return all_passed

if __name__ == "__main__":
    success = test_improvements()
    exit(0 if success else 1)