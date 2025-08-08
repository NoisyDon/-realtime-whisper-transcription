#!/usr/bin/env python3
"""Minimal GUI test to verify tkinter works in cx_Freeze GUI executable"""

import tkinter as tk
import sys
import os

def resource_path(relative_path):
    """Get path to resource, works for dev, PyInstaller, and cx_Freeze."""
    try: 
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception: 
        try:
            # cx_Freeze sets sys.frozen = True and executable path is in sys.executable
            if getattr(sys, 'frozen', False):
                base_path = os.path.dirname(sys.executable)
            else:
                # Development mode
                base_path = os.path.abspath(".")
        except Exception:
            base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def main():
    # Create debug output to see if we get this far
    log_file = resource_path("minimal_test.log")
    with open(log_file, "w") as f:
        f.write("Starting minimal GUI test\n")
        f.write(f"sys.frozen: {getattr(sys, 'frozen', False)}\n")
        f.write(f"sys.executable: {sys.executable}\n")
        
    root = tk.Tk()
    root.title("Minimal Test")
    root.geometry("300x200")
    
    label = tk.Label(root, text="GUI is working!")
    label.pack(pady=20)
    
    button = tk.Button(root, text="Close", command=root.quit)
    button.pack(pady=10)
    
    with open(log_file, "a") as f:
        f.write("GUI created successfully\n")
    
    root.mainloop()
    
    with open(log_file, "a") as f:
        f.write("GUI closed\n")

if __name__ == "__main__":
    main()