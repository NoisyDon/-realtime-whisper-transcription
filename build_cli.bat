@echo off
echo ============================================
echo Building CLI Distributable Package
echo ============================================
echo.

set DIST_NAME=RealtimeTranscriptionCLI

echo Cleaning previous build...
if exist "dist\%DIST_NAME%" rmdir /s /q "dist\%DIST_NAME%"
if exist "build\%DIST_NAME%" rmdir /s /q "build\%DIST_NAME%"

echo.
echo Starting PyInstaller build...
pyinstaller RealtimeTranscriptionCLI.spec

echo.
if exist "dist\%DIST_NAME%\%DIST_NAME%.exe" (
    echo ✓ CLI distributable build completed successfully!
    echo Location: dist\%DIST_NAME%\
    echo.
    echo Package contents:
    dir "dist\%DIST_NAME%" /b
    echo.
    echo Creating launcher batch file...
    echo @echo off > "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo Starting Real-Time Transcription CLI... >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo. >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo Note: First launch will download Whisper model ^(~40MB^) >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo This is a one-time download and will be cached for future use. >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo. >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo Press Ctrl+C to stop transcription. >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo echo. >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo %DIST_NAME%.exe >> "dist\%DIST_NAME%\Launch_CLI.bat"
    echo pause >> "dist\%DIST_NAME%\Launch_CLI.bat"
    
    echo Creating README...
    echo Real-Time Transcription CLI > "dist\%DIST_NAME%\README.txt"
    echo ============================= >> "dist\%DIST_NAME%\README.txt"
    echo. >> "dist\%DIST_NAME%\README.txt"
    echo To run the application: >> "dist\%DIST_NAME%\README.txt"
    echo   - Double-click Launch_CLI.bat >> "dist\%DIST_NAME%\README.txt"
    echo   - Or run %DIST_NAME%.exe directly >> "dist\%DIST_NAME%\README.txt"
    echo. >> "dist\%DIST_NAME%\README.txt"
    echo Usage: >> "dist\%DIST_NAME%\README.txt"
    echo   - Start the program and begin playing audio >> "dist\%DIST_NAME%\README.txt"
    echo   - Press Ctrl+C to stop transcription >> "dist\%DIST_NAME%\README.txt"
    echo   - Transcription appears in real-time in console >> "dist\%DIST_NAME%\README.txt"
    echo. >> "dist\%DIST_NAME%\README.txt"
    echo First Launch: >> "dist\%DIST_NAME%\README.txt"
    echo   - Will download Whisper model ^(~40MB^) >> "dist\%DIST_NAME%\README.txt"
    echo   - Model is cached for future use >> "dist\%DIST_NAME%\README.txt"
    echo   - Requires internet connection for first use only >> "dist\%DIST_NAME%\README.txt"
    echo. >> "dist\%DIST_NAME%\README.txt"
    echo System Requirements: >> "dist\%DIST_NAME%\README.txt"
    echo   - Windows 10/11 >> "dist\%DIST_NAME%\README.txt"
    echo   - Audio playback device >> "dist\%DIST_NAME%\README.txt"
    echo   - 2GB RAM minimum >> "dist\%DIST_NAME%\README.txt"
    
    echo.
    echo Package ready for distribution!
    echo Full path: %cd%\dist\%DIST_NAME%\
) else (
    echo ✗ CLI build failed!
    echo Check the output above for errors.
)

echo.
echo ============================================
pause