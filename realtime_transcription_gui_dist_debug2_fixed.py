#!/usr/bin/env python3
"""
Real-Time System Audio Transcription with OpenAI Whisper - GUI Version (Fixed from dist_debug2)
===============================================================================================

INSTALLATION REQUIREMENTS:
Run these commands to install dependencies:

pip install git+https://github.com/openai/whisper.git
pip install torch
pip install PyAudioWPatch
pip install numpy

USAGE:
python realtime_transcription_gui_dist_debug2_fixed.py

GUI Features:
- Real-time transcription display
- Performance statistics
- Start/Stop/Clear controls
- Copy to clipboard

NOTE: This script captures and transcribes system audio (computer speakers output),
not microphone input. It uses Windows WASAPI loopback mode.

FEATURES:
- Native 16kHz audio processing with edge trimming
- Hallucination reduction with optimized Whisper parameters
- Real-time system audio transcription
- Simple GUI interface
- Fixed console window issues for proper GUI deployment
"""

import os
import sys
import time
import queue
import threading
import collections
import numpy as np
import pyaudiowpatch as pyaudio
import whisper
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from typing import Optional, List, Tuple
import datetime

# Configuration Constants
SAMPLE_RATE = 16000      # Target sample rate in Hz
FRAME_MS = 30           # Frame duration in milliseconds
MAX_WINDOW_MS = 5000    # Maximum window duration in milliseconds
MIN_SILENCE_MS = 300    # Minimum silence duration to trigger transcription
SPEECH_PAD_MS = 200     # Padding to add at the end of speech chunks

# Derived constants
FRAME_SIZE = int(SAMPLE_RATE * FRAME_MS / 1000)  # Samples per frame
MAX_WINDOW_FRAMES = int(MAX_WINDOW_MS / FRAME_MS)  # Max frames per window
MIN_SILENCE_FRAMES = int(MIN_SILENCE_MS / FRAME_MS)  # Min silence frames
SPEECH_PAD_FRAMES = int(SPEECH_PAD_MS / FRAME_MS)  # Padding frames

import logging

# Configure logging to see debug messages
def setup_logging():
    """Setup logging with both console and file output."""
    log_handlers = [logging.StreamHandler()]
    
    # Add file logging for executables
    try:
        if getattr(sys, 'frozen', False):
            # Running as executable - log to file in executable directory
            log_file = os.path.join(os.path.dirname(sys.executable), 'transcription_debug.log')
        else:
            # Running as script - log to current directory
            log_file = 'transcription_debug.log'
        
        file_handler = logging.FileHandler(log_file, mode='w')
        log_handlers.append(file_handler)
        logging.info(f"Debug logging to: {log_file}")
    except Exception as e:
        logging.error(f"Could not setup file logging: {e}")
    
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=log_handlers,
        force=True
    )

setup_logging()

class ApplicationManager:
    """Central coordinator for multi-threaded application lifecycle management."""
    
    def __init__(self):
        self.is_running = False
        self.threads = []
        self.components = []
        self.work_queues = []
        self.logger = logging.getLogger(__name__)

    def register_thread(self, thread):
        """Register a thread for coordinated shutdown."""
        self.threads.append(thread)

    def register_component(self, component):
        """Register a component for coordinated shutdown."""
        self.components.append(component)

    def register_queue(self, work_queue):
        """Register a queue for cleanup."""
        self.work_queues.append(work_queue)

    def start(self):
        """Start the application and all components."""
        if self.is_running:
            return
        self.is_running = True
        for component in self.components:
            if hasattr(component, 'start'):
                component.start()

    def stop(self):
        """Main stop coordination method with robust shutdown."""
        if not self.is_running:
            return

        self.logger.info("Initiating shutdown...")
        self.is_running = False  # Signal all threads

        # Stop components that generate work
        for component in self.components:
            if hasattr(component, 'stop'):
                try:
                    component.stop()
                except Exception as e:
                    self.logger.error(f"Error stopping component: {e}")

        # Wait for all threads to finish
        for thread in self.threads:
            if thread.is_alive():
                self.logger.info(f"Waiting for thread {thread.name} to stop...")
                thread.join(timeout=2.0)
                if thread.is_alive():
                    self.logger.warning(f"Thread {thread.name} did not stop gracefully within 2 seconds")
                else:
                    self.logger.info(f"Thread {thread.name} stopped successfully")

        # Clean up queues
        self._cleanup_queues()

        # Final cleanup
        self.cleanup()

    def _cleanup_queues(self):
        """Empty all work queues to prevent memory leaks."""
        for q in self.work_queues:
            while not q.empty():
                try:
                    q.get_nowait()
                except queue.Empty:
                    break

    def cleanup(self):
        """Final cleanup operations."""
        self.threads.clear()
        self.components.clear()
        self.work_queues.clear()

class ManagedComponent:
    """Base class for application components with standardized lifecycle management."""
    
    def __init__(self, manager: ApplicationManager):
        self.manager = manager
        self.is_active = False
        self.threads = []
        self.resources = []
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Register with manager
        if manager:
            manager.register_component(self)

    def start(self):
        """Start component operations."""
        if self.is_active:
            return
        self.is_active = True
        self._start_internal()

    def stop(self):
        """Stop component operations."""
        if not self.is_active:
            return
        self.is_active = False
        self._stop_internal()

        # Wait for component threads
        for thread in self.threads:
            if thread.is_alive():
                thread.join(timeout=1.0)

    def cleanup(self):
        """Override for resource cleanup."""
        self.stop()
        
        # Clean up tracked resources
        for resource in self.resources:
            try:
                if hasattr(resource, 'close'):
                    resource.close()
                elif hasattr(resource, 'cleanup'):
                    resource.cleanup()
                elif hasattr(resource, 'terminate'):
                    resource.terminate()
            except Exception as e:
                self.logger.error(f"Error cleaning up resource: {e}")
        
        self.resources.clear()

    def track_resource(self, resource):
        """Track a resource for automatic cleanup."""
        self.resources.append(resource)
        return resource

    def _start_internal(self):
        """Override for component-specific start logic."""
        pass

    def _stop_internal(self):
        """Override for component-specific stop logic."""
        pass

class SystemAudioCapture(ManagedComponent):
    """Handles real-time system audio capture using WASAPI loopback."""
    
    def __init__(self, manager: ApplicationManager, target_sample_rate: int = SAMPLE_RATE):
        super().__init__(manager)
        self.target_sample_rate = target_sample_rate
        self.stream = None
        self.pyaudio_instance = None
        self.running = False
        self.loopback_device = None
        self.system_sample_rate = None
        self.shutdown_event = threading.Event()
        
    def _find_loopback_device(self):
        """Find and configure WASAPI loopback device."""
        try:
            self.pyaudio_instance = self.track_resource(pyaudio.PyAudio())
            self.loopback_device = self.pyaudio_instance.get_default_wasapi_loopback()
            
            if self.loopback_device is None:
                raise RuntimeError("No WASAPI loopback device found")
            
            self.system_sample_rate = int(self.loopback_device["defaultSampleRate"])
            
        except Exception as e:
            raise RuntimeError(f"Error finding WASAPI loopback device: {e}")
    
    def _process_audio_chunk(self, data):
        """Process raw audio data from system."""
        audio_data = np.frombuffer(data, dtype=np.int16)
        if len(audio_data) % 2 == 0:
            audio_data = audio_data.reshape(-1, 2).mean(axis=1).astype(np.int16)
        
        if self.system_sample_rate != self.target_sample_rate:
            ratio = self.system_sample_rate // self.target_sample_rate
            if ratio > 1:
                audio_data = audio_data[::ratio]
        
        target_frame_size = FRAME_SIZE
        if len(audio_data) > target_frame_size:
            audio_data = audio_data[:target_frame_size]
        elif len(audio_data) < target_frame_size:
            padding = target_frame_size - len(audio_data)
            audio_data = np.pad(audio_data, (0, padding), mode='constant')
        
        return audio_data
    
    def _start_internal(self):
        """Start system audio capture."""
        try:
            self.logger.info("Starting audio capture initialization")
            
            self._find_loopback_device()
            self.logger.info(f"Found loopback device, sample rate: {self.system_sample_rate}")
            
            system_frame_size = int(self.system_sample_rate * FRAME_MS / 1000)
            self.logger.info(f"Opening audio stream with frame size: {system_frame_size}")
            
            self.stream = self.track_resource(self.pyaudio_instance.open(
                format=pyaudio.paInt16, channels=2, rate=self.system_sample_rate,
                input=True, input_device_index=self.loopback_device["index"],
                frames_per_buffer=system_frame_size
            ))
            self.running = True
            self.logger.info("Audio capture started successfully")
            return True
        except Exception as e:
            error_msg = f"Error starting system audio capture: {e}"
            self.logger.error(error_msg)
            raise RuntimeError(error_msg)
    
    def _stop_internal(self):
        """Stop system audio capture with improved shutdown sequence."""
        self.running = False
        
        # Signal shutdown to interrupt any waiting operations
        self.shutdown_event.set()
        
        # Give a brief moment for any blocking reads to notice the shutdown
        time.sleep(0.05)
        
        if self.stream:
            try:
                # Stop the stream first to unblock any pending reads
                if hasattr(self.stream, 'is_active') and self.stream.is_active(): 
                    self.stream.stop_stream()
                    # Brief pause to ensure stream stops processing
                    time.sleep(0.02)
                
                # Close the stream
                self.stream.close()
                self.logger.debug("Audio stream closed successfully")
            except Exception as e: 
                self.logger.error(f"Error stopping stream: {e}")
            finally: 
                self.stream = None
        
        if self.pyaudio_instance:
            try: 
                self.pyaudio_instance.terminate()
                self.logger.debug("PyAudio terminated successfully")
            except Exception as e: 
                self.logger.error(f"Error terminating PyAudio: {e}")
            finally: 
                self.pyaudio_instance = None
    
    def get_audio_data(self) -> Optional[np.ndarray]:
        """Get audio data from system with timeout and shutdown awareness."""
        if not self.running or not self.stream or not self.manager.is_running: 
            return None
        
        # Check if shutdown was requested
        if self.shutdown_event.is_set():
            return None
            
        try:
            system_frame_size = int(self.system_sample_rate * FRAME_MS / 1000)
            
            # Check if stream has data available (non-blocking check)
            if hasattr(self.stream, 'get_read_available'):
                available = self.stream.get_read_available()
                if available < system_frame_size:
                    # Wait briefly for data, but respect shutdown
                    if self.shutdown_event.wait(timeout=0.01):
                        return None
                    return None  # No data available, return quickly
            
            # Attempt to read with minimal blocking
            data = self.stream.read(system_frame_size, exception_on_overflow=False)
            return self._process_audio_chunk(data)
            
        except OSError as e:
            # Stream closed or device unavailable - expected during shutdown
            if self.running and self.manager.is_running and not self.shutdown_event.is_set(): 
                self.logger.warning(f"Audio stream issue (may be shutting down): {e}")
            return None
        except Exception as e:
            if self.running and self.manager.is_running and not self.shutdown_event.is_set(): 
                self.logger.error(f"Error reading system audio: {e}")
            return None

class VoiceActivityDetector:
    """Simple energy-based Voice Activity Detection optimized for system audio."""
    def __init__(self, energy_threshold: float = 0.005):
        self.energy_threshold = energy_threshold
    
    def is_speech(self, audio_frame: np.ndarray) -> bool:
        if audio_frame.dtype != np.float32:
            audio_frame = audio_frame.astype(np.float32) / 32767.0
        rms_energy = np.sqrt(np.mean(audio_frame ** 2))
        return rms_energy > self.energy_threshold

class SilenceDrivenChunker:
    """Chunks audio based on silence detection."""
    def __init__(self, vad: VoiceActivityDetector):
        self.vad = vad
        self.audio_buffer = collections.deque(maxlen=MAX_WINDOW_FRAMES)
        self.speech_frames = []
        self.silence_count = 0
    
    def add_frame(self, audio_frame: np.ndarray) -> Optional[np.ndarray]:
        self.audio_buffer.append(audio_frame)
        is_speech = self.vad.is_speech(audio_frame)
        
        if is_speech:
            self.silence_count = 0
            if not self.speech_frames:
                lookback = min(len(self.audio_buffer), 5)
                self.speech_frames = list(self.audio_buffer)[-lookback:]
            else:
                self.speech_frames.append(audio_frame)
        elif self.speech_frames:
            self.silence_count += 1
            self.speech_frames.append(audio_frame)
        
        if self.speech_frames and (self.silence_count >= MIN_SILENCE_FRAMES or len(self.speech_frames) >= MAX_WINDOW_FRAMES):
            chunk = np.concatenate(self.speech_frames)
            self.speech_frames = []
            self.silence_count = 0
            return chunk
        return None

def get_app_data_dir():
    """Get the application data directory for storing models and cache."""
    if os.name == 'nt':  # Windows
        app_data = os.environ.get('APPDATA', os.path.expanduser('~'))
        app_dir = os.path.join(app_data, 'RealtimeTranscription')
    else:  # Linux/Mac
        app_dir = os.path.expanduser('~/.realtime_transcription')
    
    os.makedirs(app_dir, exist_ok=True)
    return app_dir

def get_models_dir():
    """Get the models directory for storing Whisper models."""
    models_dir = os.path.join(get_app_data_dir(), 'models')
    os.makedirs(models_dir, exist_ok=True)
    return models_dir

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

class WhisperTranscriber(ManagedComponent):
    """OpenAI Whisper transcription engine with dynamic model downloading."""
    def __init__(self, manager: ApplicationManager, model_name: str = "tiny"):
        super().__init__(manager)
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load Whisper model, downloading if necessary."""
        try:
            # First try to load from bundled models (development)
            bundled_model_path = resource_path(f"models/{self.model_name}.pt")
            self.logger.info(f"Checking for bundled model at: {bundled_model_path}")
            
            if os.path.exists(bundled_model_path):
                self.logger.info(f"Loading bundled Whisper model: {self.model_name}")
                self.model = self.track_resource(whisper.load_model(bundled_model_path))
                self.logger.info(f"Successfully loaded bundled model")
                return

            # Try to load from app data directory (cached)
            cached_model_dir = get_models_dir()
            cached_model_path = os.path.join(cached_model_dir, f"{self.model_name}.pt")
            
            if os.path.exists(cached_model_path):
                self.logger.info(f"Loading cached Whisper model: {self.model_name}")
                self.model = self.track_resource(whisper.load_model(cached_model_path))
                return

            # Download model for first time use
            self.logger.info(f"Downloading Whisper model '{self.model_name}' for first-time use...")
            self._download_and_cache_model()
            
        except Exception as e:
            raise RuntimeError(f"Error loading Whisper model '{self.model_name}': {e}")

    def _download_and_cache_model(self):
        """Download Whisper model and cache it in app data directory."""
        import tempfile
        import shutil
        
        try:
            # Download to temporary location first
            with tempfile.TemporaryDirectory() as temp_dir:
                self.logger.info(f"Downloading Whisper '{self.model_name}' model...")
                
                # Set temporary download path for whisper
                original_cache = os.environ.get('XDG_CACHE_HOME', '')
                os.environ['XDG_CACHE_HOME'] = temp_dir
                
                try:
                    # Download model (whisper will cache it in temp_dir)
                    model = whisper.load_model(self.model_name, download_root=temp_dir)
                    
                    # Find the downloaded model file
                    model_files = []
                    for root, dirs, files in os.walk(temp_dir):
                        for file in files:
                            if file.endswith('.pt') and self.model_name in file:
                                model_files.append(os.path.join(root, file))
                    
                    if model_files:
                        # Copy to our cache directory
                        cache_dir = get_models_dir()
                        cached_path = os.path.join(cache_dir, f"{self.model_name}.pt")
                        shutil.copy2(model_files[0], cached_path)
                        self.logger.info(f"Model cached to: {cached_path}")
                        
                        # Use the downloaded model
                        self.model = self.track_resource(model)
                    else:
                        # Fallback: just use the model from whisper's download
                        self.model = self.track_resource(model)
                        self.logger.warning("Could not cache model file, using temporary download")
                        
                finally:
                    # Restore original cache environment
                    if original_cache:
                        os.environ['XDG_CACHE_HOME'] = original_cache
                    elif 'XDG_CACHE_HOME' in os.environ:
                        del os.environ['XDG_CACHE_HOME']
                        
        except Exception as e:
            self.logger.error(f"Failed to download model: {e}")
            # Fallback to direct whisper download (will use system cache)
            self.model = self.track_resource(whisper.load_model(self.model_name))
    
    def transcribe_chunk(self, audio_chunk: np.ndarray) -> str:
        try:
            if audio_chunk.dtype != np.float32:
                audio_chunk = audio_chunk.astype(np.float32) / 32767.0
            
            audio_chunk = np.clip(audio_chunk, -1.0, 1.0)
            
            if len(audio_chunk) < int(SAMPLE_RATE * 0.5):
                return ""
            
            # Comprehensive fix for GUI execution environment
            import tempfile
            import io
            import contextlib
            
            # Save original values
            original_temp = os.environ.get('TEMP', '')
            original_tmp = os.environ.get('TMP', '')
            original_stdout = sys.stdout
            original_stderr = sys.stderr
            temp_dir = None
            
            try:
                # Set up proper temporary directory
                if getattr(sys, 'frozen', False):
                    exe_dir = os.path.dirname(sys.executable)
                    temp_dir = os.path.join(exe_dir, 'temp_whisper')
                    os.makedirs(temp_dir, exist_ok=True)
                    os.environ['TEMP'] = temp_dir
                    os.environ['TMP'] = temp_dir
                
                # Redirect stdout/stderr to prevent write issues
                stdout_capture = io.StringIO()
                stderr_capture = io.StringIO()
                sys.stdout = stdout_capture
                sys.stderr = stderr_capture
                
                # Use a minimal transcription approach
                result = self.model.transcribe(
                    audio_chunk,
                    language="en",
                    task="transcribe",
                    verbose=False,
                    condition_on_previous_text=False,
                    word_timestamps=False,
                    fp16=False,
                    temperature=0.0,  # Use greedy decoding for consistency
                    compression_ratio_threshold=2.4,
                    logprob_threshold=-1.0,
                    no_speech_threshold=0.6
                )
                
                text = result.get("text", "").strip() if result else ""
                return text
                
            finally:
                # Restore everything
                sys.stdout = original_stdout
                sys.stderr = original_stderr
                
                if temp_dir:
                    if original_temp:
                        os.environ['TEMP'] = original_temp
                    elif 'TEMP' in os.environ:
                        del os.environ['TEMP']
                    
                    if original_tmp:
                        os.environ['TMP'] = original_tmp
                    elif 'TMP' in os.environ:
                        del os.environ['TMP']
                    
        except Exception as e:
            logging.error(f"Transcription error: {e}")
            # Log more details about the error
            import traceback
            logging.error(f"Full traceback: {traceback.format_exc()}")
            return ""

class TranscriptionGUI:
    """GUI for real-time transcription."""
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Real-Time Transcription")
        self.root.geometry("800x600")
        
        # Initialize logger
        self.logger = logging.getLogger(__name__)
        
        # Initialize application manager
        self.manager = ApplicationManager()
        
        self.audio_capture = None
        self.vad = VoiceActivityDetector()
        self.chunker = SilenceDrivenChunker(self.vad)
        self.transcriber = None
        
        self.transcription_queue = queue.Queue()
        self.manager.register_queue(self.transcription_queue)
        
        self.running = False
        self.transcription_thread = None
        self.audio_thread = None
        self.is_closing = False
        
        self.setup_gui()
        
    def setup_gui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        self.text_area = scrolledtext.ScrolledText(main_frame, wrap=tk.WORD, width=80, height=20, font=('Arial', 10))
        self.text_area.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        stats_frame = ttk.LabelFrame(main_frame, text="Stats", padding="5")
        stats_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.status_var = tk.StringVar(value="Status: Stopped")
        ttk.Label(stats_frame, textvariable=self.status_var).pack(side=tk.LEFT, padx=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, sticky="ew")
        
        self.start_button = ttk.Button(button_frame, text="Start", command=self.start_transcription)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="Stop", command=self.stop_transcription, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(button_frame, text="Clear", command=self.clear_transcription)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        self.copy_button = ttk.Button(button_frame, text="Copy", command=self.copy_to_clipboard)
        self.copy_button.pack(side=tk.LEFT, padx=5)
        
    def start_transcription(self):
        try:
            # Initialize components with manager
            self.audio_capture = SystemAudioCapture(self.manager)
            self.transcriber = WhisperTranscriber(self.manager)
            
            # Start the application manager and components
            self.manager.start()
            
            self.running = True
            
            # Create and register threads
            self.transcription_thread = threading.Thread(target=self._transcription_worker, daemon=True, name="TranscriptionWorker")
            self.audio_thread = threading.Thread(target=self._audio_worker, daemon=True, name="AudioWorker")
            
            self.manager.register_thread(self.transcription_thread)
            self.manager.register_thread(self.audio_thread)
            
            self.transcription_thread.start()
            self.audio_thread.start()
            
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.status_var.set("Status: Running")
        except Exception as e:
            self.stop_transcription()  # Clean up on failure
            messagebox.showerror("Error", f"Failed to start transcription: {e}")

    def stop_transcription(self):
        if not self.running and not self.manager.is_running: 
            return
        
        self.running = False

        # Send shutdown signal to transcription worker
        try:
            self.transcription_queue.put_nowait(None)
        except queue.Full:
            pass

        # Use application manager for coordinated shutdown
        self.manager.stop()

        # Complete memory and queue clearing
        self._clear_all_memory_and_queues()

        # Update UI state
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("Status: Stopped")

        # Clear threads references
        self.transcription_thread = None
        self.audio_thread = None
        self.audio_capture = None
        self.transcriber = None

    def _clear_all_memory_and_queues(self):
        """Clear all memory buffers, queues, and reset component state."""
        # Clear and reset audio chunker completely
        self.chunker = SilenceDrivenChunker(self.vad)
        
        # Clear transcription queue completely
        while not self.transcription_queue.empty():
            try:
                self.transcription_queue.get_nowait()
            except queue.Empty:
                break
        
        # Reset any audio buffers in components if they exist
        if hasattr(self, 'audio_capture') and self.audio_capture:
            # Audio capture doesn't maintain state, but ensure it's clean
            pass
            
        # Note: WhisperTranscriber model remains loaded for performance,
        # but has no internal state to clear

    def clear_transcription(self):
        self.stop_transcription()
        self.text_area.delete(1.0, tk.END)
        self.status_var.set("Status: Cleared and Stopped")

    
    def copy_to_clipboard(self):
        text = self.text_area.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_var.set("Status: Copied")
            self.root.after(2000, lambda: self.status_var.set("Status: Running" if self.manager.is_running else "Status: Stopped"))
    
    def append_transcription(self, text):
        self.logger.info(f"append_transcription called with: '{text}'")
        self.text_area.insert(tk.END, f"{text} ")
        self.text_area.see(tk.END)
        self.logger.info("Text inserted into GUI successfully")
    
    def _audio_worker(self):
        audio_frames_received = 0
        chunks_created = 0
        last_debug_time = time.time()
        
        while self.manager.is_running and self.running:
            try:
                # Check for shutdown more frequently
                if hasattr(self.audio_capture, 'shutdown_event') and self.audio_capture.shutdown_event.is_set():
                    break
                    
                audio_data = self.audio_capture.get_audio_data()
                if audio_data is not None:
                    audio_frames_received += 1
                    chunk = self.chunker.add_frame(audio_data)
                    if chunk is not None: 
                        chunks_created += 1
                        try:
                            self.transcription_queue.put(chunk, timeout=0.1)
                        except queue.Full:
                            # Skip this chunk if queue is full
                            pass
                else:
                    # No audio data available, sleep briefly to avoid busy-waiting
                    time.sleep(0.01)
                
                # Debug output every 5 seconds
                current_time = time.time()
                if current_time - last_debug_time > 5.0:
                    last_debug_time = current_time
                    
            except Exception as e: 
                if self.manager.is_running and self.running:
                    logging.error(f"Audio worker error: {e}")
                    # Sleep on error to avoid rapid error loops
                    time.sleep(0.1)
    
    def _transcription_worker(self):
        chunks_processed = 0
        successful_transcriptions = 0
        last_debug_time = time.time()
        
        while self.manager.is_running and self.running:
            try:
                chunk = self.transcription_queue.get(timeout=0.5)
                if chunk is None:  # Shutdown signal
                    break
                
                chunks_processed += 1
                text = self.transcriber.transcribe_chunk(chunk)
                
                # Log transcription results for debugging
                if text:
                    self.logger.info(f"Transcription result: '{text}' (length: {len(text)})")
                else:
                    self.logger.info("Transcription result: empty or None")
                
                if text and self.manager.is_running: 
                    successful_transcriptions += 1
                    self.logger.info(f"Sending to GUI via root.after: '{text}'")
                    self.root.after(0, self.append_transcription, text)
                    
                self.transcription_queue.task_done()
                
                # Debug output every 10 chunks
                if chunks_processed % 10 == 0:
                    pass  # Could add logging here if needed
                    
            except queue.Empty: 
                # Debug output every 5 seconds during idle
                current_time = time.time()
                if current_time - last_debug_time > 5.0:
                    last_debug_time = current_time
                continue
            except Exception as e: 
                if self.manager.is_running:
                    logging.error(f"Transcription worker error: {e}")
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        if not self.is_closing:
            self.is_closing = True
            self.stop_transcription()
            # Give a moment for cleanup
            self.root.after(100, self.root.destroy)

def main():
    try:
        app = TranscriptionGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("Fatal Error", f"An unexpected error occurred: {e}")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())