# Distributable Package Build Instructions

## 🎯 Overview
This document provides instructions for building distributable packages of the Real-Time Transcription application with dynamic Whisper model downloading and `app.ico` integration.

## 📋 Prerequisites

### 1. Install PyInstaller
```bash
pip install pyinstaller
```

### 2. Optional: Install GUI Builder
```bash
pip install auto-py-to-exe
```

## 🚀 Quick Start - Automated Building

### Build Both Packages (Recommended)
```batch
build_all.bat
```

### Build Individual Packages
```batch
# GUI package only
build_gui.bat

# CLI package only  
build_cli.bat
```

## 🔧 Manual Building

### Using Spec Files (Recommended)
```bash
# GUI distributable package
pyinstaller RealtimeTranscriptionGUI.spec

# CLI distributable package
pyinstaller RealtimeTranscriptionCLI.spec
```

## 📁 Package Structure

### Created Spec Files
- `RealtimeTranscriptionGUI.spec` - GUI package configuration with folder output
- `RealtimeTranscriptionCLI.spec` - CLI package configuration with folder output
- `build_gui.bat` - Automated GUI package builder
- `build_cli.bat` - Automated CLI package builder  
- `build_all.bat` - Build both packages script

### Output Structure
```
dist/
├── RealtimeTranscriptionGUI/          (GUI Package)
│   ├── RealtimeTranscriptionGUI.exe   (Main executable with app.ico)
│   ├── Launch_GUI.bat                 (Easy launcher)
│   ├── README.txt                     (User instructions)
│   ├── app.ico                        (Application icon)
│   ├── _internal/                     (Python libraries)
│   └── [other dependencies]
│
├── RealtimeTranscriptionCLI/          (CLI Package)
│   ├── RealtimeTranscriptionCLI.exe   (Main executable with app.ico)
│   ├── Launch_CLI.bat                 (Easy launcher)
│   ├── README.txt                     (User instructions)
│   ├── app.ico                        (Application icon)
│   ├── _internal/                     (Python libraries)
│   └── [other dependencies]
```

### Build Artifacts
```
build/
├── RealtimeTranscriptionGUI/     (GUI build artifacts)
├── RealtimeTranscriptionCLI/     (CLI build artifacts)
```

## 🎨 Icon Integration

Both executables display the `app.ico` icon:
- **In File Explorer**: Icon appears next to executable files
- **In Taskbar**: Icon shows when application is running
- **In Window Title**: Icon appears in GUI window title bar

## 📦 Package Features

### Dynamic Whisper Model System
- **No Pre-bundled Models**: Packages don't include Whisper models
- **First-Run Download**: Models download automatically on first use (~40MB)
- **Smart Caching**: Models cached in `%APPDATA%\RealtimeTranscription\models\`
- **Offline After Setup**: No internet needed after first-time setup

### GUI Package Features (`RealtimeTranscriptionGUI/`)
- **Folder Structure**: Organized distributable folder
- **Windowed**: No console window
- **Icon**: `app.ico` integration
- **Launcher**: `Launch_GUI.bat` for easy startup
- **Documentation**: Built-in README.txt

### CLI Package Features (`RealtimeTranscriptionCLI/`)
- **Folder Structure**: Organized distributable folder
- **Console**: Visible command prompt
- **Icon**: `app.ico` integration  
- **Launcher**: `Launch_CLI.bat` with pause
- **Documentation**: Built-in README.txt

## 🔍 Distribution & Deployment

### Package Deployment
1. **Zip Package**: Compress entire folder for distribution
2. **Copy Deployment**: Copy folder to target systems
3. **Network Share**: Place on shared drive for organization use

### First-Time User Experience
```
1. User runs Launch_GUI.bat or Launch_CLI.bat
2. Application detects missing Whisper model
3. Downloads "tiny" model (~40MB) with progress indication
4. Caches model to %APPDATA%\RealtimeTranscription\models\
5. Future launches use cached model (no internet required)
```

### System Requirements
- **OS**: Windows 10/11
- **RAM**: 2GB minimum, 4GB recommended  
- **Storage**: 100MB for app + 50MB for cached model
- **Audio**: WASAPI-compatible audio system
- **Internet**: Required for first launch only
- **Permissions**: Standard user (no admin required)

## 🔍 Troubleshooting

### Build Configuration

#### Package Size
- **GUI Package**: ~80-120MB (no Whisper model bundled)
- **CLI Package**: ~80-120MB (no Whisper model bundled)
- **Download**: ~40MB Whisper model on first use

#### Build Time
- **Expected Time**: 3-8 minutes (faster without model bundling)
- **RAM Usage**: ~3GB during build
- **Disk Space**: ~1GB for build artifacts

### Common Issues

#### 1. Missing Icon
```bash
# Ensure app.ico exists in project root
dir app.ico
```

#### 2. Build Fails
```bash
# Check Python environment
python --version
pip list | findstr pyinstaller
```

#### 3. First Launch Issues
- **No Internet**: Model download will fail, inform user
- **Firewall**: May block Whisper download, check settings
- **Disk Space**: Ensure 100MB free in %APPDATA%

## 📝 Build Logs

Build logs are saved in:
- `build/RealtimeTranscriptionGUI/warn-RealtimeTranscriptionGUI.txt`
- `build/RealtimeTranscriptionCLI/warn-RealtimeTranscriptionCLI.txt`

## 🧪 Testing Package

### GUI Package Testing
```batch
# Navigate to package
cd dist\RealtimeTranscriptionGUI

# Test launcher
Launch_GUI.bat

# Or test direct execution
RealtimeTranscriptionGUI.exe
```

### CLI Package Testing
```batch
# Navigate to package
cd dist\RealtimeTranscriptionCLI

# Test launcher
Launch_CLI.bat

# Or test direct execution
RealtimeTranscriptionCLI.exe
```

### Verification Checklist
- ✅ Package folders created in `dist/`
- ✅ Launcher batch files work
- ✅ App icon displays correctly
- ✅ Audio devices detected
- ✅ Whisper model downloads on first run
- ✅ Model cached for subsequent runs
- ✅ Transcription works
- ✅ Stop button functions properly
- ✅ Window closes gracefully

## 🔄 Rebuilding

To rebuild after code changes:
1. Run `build_all.bat` 
2. Or use individual build scripts
3. Test the new packages
4. Clear user cache if model loading logic changed

### Cache Management
Users can clear cached models by deleting:
```
%APPDATA%\RealtimeTranscription\models\
```

The build system automatically creates fresh packages with the latest code and icon integration.