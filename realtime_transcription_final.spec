# -*- mode: python ; coding: utf-8 -*-
# FINAL CLEAN BUILD - GUI-only version with thread-safe fixes

block_cipher = None

datas = [
    (r'C:\Users\brand\AppData\Roaming\Python\Python313\site-packages\whisper\assets\gpt2.tiktoken', 'whisper/assets'),
    (r'C:\Users\brand\AppData\Roaming\Python\Python313\site-packages\whisper\assets\multilingual.tiktoken', 'whisper/assets'),
    (r'C:\Users\brand\AppData\Roaming\Python\Python313\site-packages\whisper\assets\mel_filters.npz', 'whisper/assets'),
    (r'C:\Users\brand\AppData\Roaming\Python\Python313\site-packages\whisper\normalizers', 'whisper/normalizers'),
]

hiddenimports = [
    'whisper', 'whisper.model', 'whisper.audio', 'whisper.decoding', 'whisper.tokenizer',
    'whisper.normalizers.english', 'pyaudiowpatch', 'numpy', 'torch',
    'tkinter', 'tkinter.ttk', 'tkinter.scrolledtext', 'tkinter.messagebox',
    'numba', 'threading', 'queue', 'collections', 'time', 'shutil', 'urllib.request',
]

a = Analysis(
    ['realtime_transcription_gui.py'],
    pathex=[],
    binaries=[],
    datas=[('models', 'models')],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['scipy', 'pandas', 'matplotlib', 'jupyter', 'notebook', 'IPython'],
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
    name='RealtimeTranscription',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # GUI-only mode with thread-safe fixes applied
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='RealtimeTranscription',
)