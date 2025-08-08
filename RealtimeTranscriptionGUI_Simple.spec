# -*- mode: python ; coding: utf-8 -*-
# Minimal PyInstaller spec for GUI version - Avoids pkg_resources issues

block_cipher = None

# Minimal hidden imports
hiddenimports = [
    'whisper', 'whisper.model', 'whisper.audio', 'whisper.decoding', 'whisper.tokenizer',
    'whisper.normalizers.english', 'pyaudiowpatch', 'numpy', 'torch',
    'tkinter', 'tkinter.ttk', 'tkinter.scrolledtext', 'tkinter.messagebox',
    'threading', 'queue', 'logging', 'pathlib'
]

a = Analysis(
    ['realtime_transcription_gui.py'],
    pathex=[],
    binaries=[],
    datas=[('app.ico', '.')],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'scipy', 'pandas', 'matplotlib', 'jupyter', 'notebook', 'IPython',
        'pkg_resources', 'jaraco', 'setuptools', 'importlib_metadata', 'zipp'
    ],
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
    exclude_binaries=True,
    name='RealtimeTranscriptionGUI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,  # Enable console for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app.ico'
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