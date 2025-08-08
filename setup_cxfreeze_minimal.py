"""
cx_Freeze setup script - Minimal version
Includes only essential packages to avoid dependency loops
"""

from cx_Freeze import setup, Executable

# Define the main script
main_script = "realtime_transcription_gui.py"

# Minimal build options to avoid dependency issues
build_exe_options = {
    # Only essential packages
    "packages": [
        "whisper", "pyaudiowpatch", "tkinter", "numpy", "torch", 
        "numba", "numba.core", "numba.core.types", "llvmlite"
    ],
    
    # Essential modules
    "includes": [
        "pyaudiowpatch", "whisper", "numba", "numba.core", 
        "numba.core.types", "numba.core.types.scalars"
    ],
    
    # Exclude problematic packages
    "excludes": [
        "scipy", "pandas", "matplotlib", "jupyter", "notebook", "IPython",
        "setuptools", "pkg_resources", "jaraco", "importlib_metadata", "zipp",
        "idna", "urllib3", "charset_normalizer", "certifi", "requests"
    ],
    
    # Include files
    "include_files": [("app.ico", "app.ico")],
    
    # Build directory
    "build_exe": "dist_final_working",
    
    # Minimal optimization
    "optimize": 0,
}

# Create executable
executables = [
    Executable(
        main_script,
        target_name="RealtimeTranscriptionGUI.exe",
        icon="app.ico",
        base="Console"
    )
]

# Setup
setup(
    name="RealtimeTranscriptionGUI",
    version="1.0",
    description="Real-time audio transcription (Minimal Build)",
    options={"build_exe": build_exe_options},
    executables=executables
)