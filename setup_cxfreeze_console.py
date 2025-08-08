"""
cx_Freeze setup script for Real-time Transcription GUI (Console Version)
Alternative to PyInstaller with console output for debugging
"""

import sys
from cx_Freeze import setup, Executable
import os

# Define the main script
main_script = "realtime_transcription_gui.py"

# Build options
build_exe_options = {
    # Packages to include
    "packages": [
        "whisper", "whisper.model", "whisper.audio", "whisper.decoding", "whisper.tokenizer",
        "whisper.normalizers.english", "pyaudiowpatch", "numpy", "torch", "torchaudio", "torchvision",
        "tkinter", "tkinter.ttk", "tkinter.scrolledtext", "tkinter.messagebox",
        "threading", "queue", "logging", "pathlib", "collections", "time", "shutil",
        "urllib.request", "json", "os", "sys", "warnings", "typing", "functools",
        "numba", "llvmlite", "regex", "av", "soundfile"
    ],
    
    # Modules to include
    "includes": [
        "pyaudiowpatch", "whisper", "torch", "numpy", "numba", "av", "soundfile",
        "tkinter", "tkinter.ttk", "tkinter.scrolledtext", "tkinter.messagebox"
    ],
    
    # Modules to exclude (avoid problematic packages)
    "excludes": [
        "scipy", "pandas", "matplotlib", "jupyter", "notebook", "IPython",
        "setuptools", "pkg_resources", "jaraco", "importlib_metadata"
    ],
    
    # Include files (icon and other assets)
    "include_files": [
        ("app.ico", "app.ico"),
        ("README.md", "README.md")
    ],
    
    # Build directory
    "build_exe": "build_cxfreeze_console/RealtimeTranscriptionGUI_Console",
    
    # Additional options
    "optimize": 0,  # No optimization to avoid issues
    "zip_include_packages": ["*"],
    "zip_exclude_packages": [],
}

# Create executable
executables = [
    Executable(
        main_script,
        target_name="RealtimeTranscriptionGUI_Console.exe",
        icon="app.ico",
        base=None  # Console application (shows console window for debugging)
    )
]

# Setup
setup(
    name="RealtimeTranscriptionGUI_Console",
    version="1.0",
    description="Real-time audio transcription using OpenAI Whisper (Console Debug Version)",
    author="Realtime Transcription Project",
    options={"build_exe": build_exe_options},
    executables=executables
)