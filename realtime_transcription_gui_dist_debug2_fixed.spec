# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['realtime_transcription_gui_dist_debug2_fixed.py'],
    pathex=[],
    binaries=[],
    datas=[('models', 'models'), ('app.ico', '.'), ('C:\\Users\\brand\\AppData\\Roaming\\Python\\Python313\\site-packages\\whisper\\assets', 'whisper\\assets'), ('C:\\Users\\brand\\AppData\\Roaming\\Python\\Python313\\site-packages\\whisper\\normalizers\\english.json', 'whisper\\normalizers')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='RealtimeTranscriptionGUI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app.ico',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='RealtimeTranscriptionGUI_dist_debug2_fixed',
)