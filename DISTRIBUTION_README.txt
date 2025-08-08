Real-Time System Audio Transcription - Distribution Guide
=======================================================

This directory contains two versions of the real-time audio transcription application:

## RECOMMENDED VERSION (FOR NORMAL USE):
📁 dist_fixed/RealtimeTranscription_Fixed/
   └── RealtimeTranscription_Fixed.exe ⭐ **USE THIS ONE**
   
   - Clean GUI-only interface (no console window)
   - Fixed thread safety issues for stable operation
   - Resolves the "invalid command name" error
   - Professional appearance for end users

## CONSOLE VERSION (FOR DEBUGGING):
📁 RealtimeTranscription_Console/RealtimeTranscription_Console/
   └── RealtimeTranscription_Console.exe 🔧 **DEBUG ONLY**
   
   - Shows console window for debug output
   - Used for development and troubleshooting
   - Identical functionality but with verbose logging
   - Only use if GUI version has issues

## WHICH VERSION TO USE:

✅ **For normal use**: Use `RealtimeTranscription_Fixed.exe`
   - Clean interface, no console window
   - Stable and thread-safe
   - Recommended for all users

🔧 **For debugging**: Use `RealtimeTranscription_Console.exe` 
   - Only if you need to see error messages
   - For developers or troubleshooting
   - Shows debug output in console

## DISTRIBUTION:

Both versions are fully portable:
- No installation required
- Copy entire folder to any Windows PC
- Models download automatically on first run
- Fully offline after initial setup

## TECHNICAL NOTES:

The GUI version (RealtimeTranscription_Fixed) includes critical fixes for:
- Widget reference corruption in GUI-only mode
- Thread safety issues with Tkinter
- "invalid command name.!frame.!frame2.!button" error
- Stable multi-threaded GUI operations

Generated with Claude Code: https://claude.ai/code