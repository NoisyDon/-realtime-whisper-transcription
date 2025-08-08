#!/usr/bin/env python3
"""
Utility to enable/disable debug mode in the transcription scripts.
This modifies the DEBUG_MODE flag in both CLI and GUI versions.
"""

import sys
import os

def toggle_debug_mode(enable=True):
    """Toggle debug mode in both transcription files."""
    files_to_modify = [
        'realtime_transcription.py',
        'realtime_transcription_gui.py'
    ]
    
    old_line = "DEBUG_MODE = False      # Set to True to enable debug output"
    new_line = f"DEBUG_MODE = {enable}      # Set to True to enable debug output"
    
    modified_files = []
    
    for filename in files_to_modify:
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if old_line in content or new_line in content:
                    # Replace both possible states
                    content = content.replace("DEBUG_MODE = True      # Set to True to enable debug output", new_line)
                    content = content.replace("DEBUG_MODE = False      # Set to True to enable debug output", new_line)
                    
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    modified_files.append(filename)
                    print(f"[OK] Updated {filename}")
                else:
                    print(f"[WARNING] DEBUG_MODE not found in {filename}")
            except Exception as e:
                print(f"[ERROR] Error modifying {filename}: {e}")
        else:
            print(f"[WARNING] File not found: {filename}")
    
    return modified_files

def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        enable = sys.argv[1].lower() in ['true', '1', 'on', 'enable', 'yes']
    else:
        # Default to enabling debug mode
        enable = True
    
    print(f"{'Enabling' if enable else 'Disabling'} debug mode...")
    modified_files = toggle_debug_mode(enable)
    
    if modified_files:
        print(f"\nDebug mode {'enabled' if enable else 'disabled'} in {len(modified_files)} files.")
        print("\nWhen debug mode is enabled, you'll see:")
        print("- Audio energy levels and VAD decisions")
        print("- Raw and filtered transcription results")
        print("- Chunk processing information")
        print("- Detailed error messages")
    else:
        print("No files were modified.")

if __name__ == "__main__":
    main()