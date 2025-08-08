import PyInstaller.__main__

PyInstaller.__main__.run([
    'realtime_transcription_gui_v4_checkpoint.py',
    '--onefile',
    '--windowed',
    '--name=RealtimeTranscriber',
    '--add-data=models;models',
    '--add-data=app.ico;.',
    '--icon=app.ico',
    '--noconfirm'
])