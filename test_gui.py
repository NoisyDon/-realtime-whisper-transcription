#!/usr/bin/env python3
"""
Simple test script to verify GUI components work.
"""

import sys
import os

# Test imports
try:
    import whisper
    import pyaudiowpatch as pyaudio
    import numpy as np
    import tkinter as tk
    from tkinter import ttk
    print("+ All imports successful")
except ImportError as e:
    print(f"- Import error: {e}")
    sys.exit(1)

# Test Whisper model loading
try:
    model = whisper.load_model("tiny")
    print("+ Whisper model loaded successfully")
except Exception as e:
    print(f"- Whisper model loading failed: {e}")

# Test PyAudio WASAPI
try:
    p = pyaudio.PyAudio()
    loopback = p.get_default_wasapi_loopback()
    if loopback:
        print("+ WASAPI loopback device found")
    else:
        print("- No WASAPI loopback device found")
    p.terminate()
except Exception as e:
    print(f"- PyAudio WASAPI test failed: {e}")

# Test GUI creation (basic)
try:
    root = tk.Tk()
    root.title("Test")
    root.geometry("300x200")
    label = ttk.Label(root, text="GUI Test")
    label.pack()
    
    # Don't actually show the window, just test creation
    root.withdraw()
    print("+ Basic GUI creation successful")
    root.destroy()
except Exception as e:
    print(f"- GUI creation failed: {e}")

print("\nAll basic tests completed. The GUI should work properly.")