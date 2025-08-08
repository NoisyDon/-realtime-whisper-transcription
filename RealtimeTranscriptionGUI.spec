# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for GUI version - Distributable folder structure
# Creates a folder with executable and supporting files


block_cipher = None

# Hidden imports for all required modules
hiddenimports = [
    'whisper', 'whisper.model', 'whisper.audio', 'whisper.decoding', 'whisper.tokenizer',
    'whisper.normalizers.english', 'pyaudiowpatch', 'numpy', 'torch',
    'tkinter', 'tkinter.ttk', 'tkinter.scrolledtext', 'tkinter.messagebox',
    'numba', 'threading', 'queue', 'collections', 'time', 'shutil', 'urllib.request',
    'logging', 'os', 'sys', 'pathlib',
    'importlib_metadata', 'zipp'
]

a = Analysis(
    ['realtime_transcription_gui.py'],
    pathex=[],
    binaries=[],
    datas=[('app.ico', '.'), ('README.md', '.')],  # Include icon and readme, no models folder
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes_from_runtime_hooks=['pyi_rth_pkgres'],
    excludes=['scipy', 'pandas', 'matplotlib', 'jupyter', 'notebook', 'IPython', 'pkg_resources', 'jaraco'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,  # Create folder structure, not single file
    name='RealtimeTranscriptionGUI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # Disable UPX for better compatibility
    console=True,  # Enable console for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app.ico'  # Use app.ico as the application icon
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='RealtimeTranscriptionGUI'
)