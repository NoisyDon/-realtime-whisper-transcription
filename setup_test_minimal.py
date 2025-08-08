from cx_Freeze import setup, Executable

# Main script
main_script = "test_gui_minimal.py"

# Minimal build options to test GUI
build_exe_options = {
    # Only tkinter
    "packages": ["tkinter"],
    
    # Build directory
    "build_exe": "dist_test_minimal",
    
    # Minimal optimization
    "optimize": 0,
}

# Create executable
executables = [
    Executable(
        main_script,
        target_name="TestMinimal.exe",
        base="Win32GUI"
    )
]

# Setup
setup(
    name="MinimalGUITest",
    version="1.0",
    description="Minimal GUI test",
    options={"build_exe": build_exe_options},
    executables=executables
)