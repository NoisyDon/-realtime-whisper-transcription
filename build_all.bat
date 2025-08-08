@echo off
echo ================================================================
echo Building Complete Distributable Packages (GUI + CLI)
echo ================================================================
echo.

echo Cleaning all previous builds...
if exist "dist\RealtimeTranscriptionGUI" rmdir /s /q "dist\RealtimeTranscriptionGUI"
if exist "dist\RealtimeTranscriptionCLI" rmdir /s /q "dist\RealtimeTranscriptionCLI"
if exist "build\RealtimeTranscriptionGUI" rmdir /s /q "build\RealtimeTranscriptionGUI"
if exist "build\RealtimeTranscriptionCLI" rmdir /s /q "build\RealtimeTranscriptionCLI"

echo.
echo =======================================
echo Building GUI Distributable Package...
echo =======================================
pyinstaller RealtimeTranscriptionGUI.spec

echo.
echo =======================================
echo Building CLI Distributable Package...
echo =======================================
pyinstaller RealtimeTranscriptionCLI.spec

echo.
echo =================================================================
echo Post-Build: Creating Launchers and Documentation
echo =================================================================

set GUI_SUCCESS=false
set CLI_SUCCESS=false

if exist "dist\RealtimeTranscriptionGUI\RealtimeTranscriptionGUI.exe" (
    set GUI_SUCCESS=true
    echo Creating GUI launcher and docs...
    
    rem Create GUI launcher
    echo @echo off > "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    echo echo Starting Real-Time Transcription GUI... >> "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    echo echo. >> "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    echo echo Note: First launch will download Whisper model ^(~40MB^) >> "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    echo echo This is a one-time download and will be cached for future use. >> "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    echo echo. >> "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    echo RealtimeTranscriptionGUI.exe >> "dist\RealtimeTranscriptionGUI\Launch_GUI.bat"
    
    rem Create GUI README
    call :CreateGUIReadme
)

if exist "dist\RealtimeTranscriptionCLI\RealtimeTranscriptionCLI.exe" (
    set CLI_SUCCESS=true
    echo Creating CLI launcher and docs...
    
    rem Create CLI launcher
    echo @echo off > "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo Starting Real-Time Transcription CLI... >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo. >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo Note: First launch will download Whisper model ^(~40MB^) >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo This is a one-time download and will be cached for future use. >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo. >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo Press Ctrl+C to stop transcription. >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo echo. >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo RealtimeTranscriptionCLI.exe >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    echo pause >> "dist\RealtimeTranscriptionCLI\Launch_CLI.bat"
    
    rem Create CLI README
    call :CreateCLIReadme
)

echo.
echo =================================================================
echo Build Summary
echo =================================================================

if "%GUI_SUCCESS%"=="true" (
    echo ✓ GUI Package: SUCCESS
    echo   Location: dist\RealtimeTranscriptionGUI\
    echo   Contents: 
    dir "dist\RealtimeTranscriptionGUI" /b | findstr /v "^$"
) else (
    echo ✗ GUI Package: FAILED
)

echo.

if "%CLI_SUCCESS%"=="true" (
    echo ✓ CLI Package: SUCCESS  
    echo   Location: dist\RealtimeTranscriptionCLI\
    echo   Contents:
    dir "dist\RealtimeTranscriptionCLI" /b | findstr /v "^$"
) else (
    echo ✗ CLI Package: FAILED
)

echo.
echo =================================================================
echo Distribution Ready!
echo =================================================================
echo Distributable packages created in dist\ folder:
if "%GUI_SUCCESS%"=="true" echo   - RealtimeTranscriptionGUI\ ^(Windows GUI version^)
if "%CLI_SUCCESS%"=="true" echo   - RealtimeTranscriptionCLI\ ^(Command-line version^)
echo.
echo Each package includes:
echo   - Main executable with app.ico
echo   - Launch batch file
echo   - README.txt with instructions
echo   - All required libraries
echo.
echo First-time users need internet to download Whisper model ^(~40MB^)
echo Model is cached locally after first download.
echo =================================================================
pause
goto :eof

:CreateGUIReadme
echo Real-Time Transcription GUI > "dist\RealtimeTranscriptionGUI\README.txt"
echo ============================== >> "dist\RealtimeTranscriptionGUI\README.txt"
echo. >> "dist\RealtimeTranscriptionGUI\README.txt"
echo To run the application: >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Double-click Launch_GUI.bat >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Or run RealtimeTranscriptionGUI.exe directly >> "dist\RealtimeTranscriptionGUI\README.txt"
echo. >> "dist\RealtimeTranscriptionGUI\README.txt"
echo First Launch: >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Will download Whisper model ^(~40MB^) >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Model is cached for future use >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Requires internet connection for first use only >> "dist\RealtimeTranscriptionGUI\README.txt"
echo. >> "dist\RealtimeTranscriptionGUI\README.txt"
echo System Requirements: >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Windows 10/11 >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - Audio playback device >> "dist\RealtimeTranscriptionGUI\README.txt"
echo   - 2GB RAM minimum >> "dist\RealtimeTranscriptionGUI\README.txt"
goto :eof

:CreateCLIReadme
echo Real-Time Transcription CLI > "dist\RealtimeTranscriptionCLI\README.txt"
echo ============================= >> "dist\RealtimeTranscriptionCLI\README.txt"
echo. >> "dist\RealtimeTranscriptionCLI\README.txt"
echo To run the application: >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Double-click Launch_CLI.bat >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Or run RealtimeTranscriptionCLI.exe directly >> "dist\RealtimeTranscriptionCLI\README.txt"
echo. >> "dist\RealtimeTranscriptionCLI\README.txt"
echo Usage: >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Start the program and begin playing audio >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Press Ctrl+C to stop transcription >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Transcription appears in real-time in console >> "dist\RealtimeTranscriptionCLI\README.txt"
echo. >> "dist\RealtimeTranscriptionCLI\README.txt"
echo First Launch: >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Will download Whisper model ^(~40MB^) >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Model is cached for future use >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Requires internet connection for first use only >> "dist\RealtimeTranscriptionCLI\README.txt"
echo. >> "dist\RealtimeTranscriptionCLI\README.txt"
echo System Requirements: >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Windows 10/11 >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - Audio playback device >> "dist\RealtimeTranscriptionCLI\README.txt"
echo   - 2GB RAM minimum >> "dist\RealtimeTranscriptionCLI\README.txt"
goto :eof