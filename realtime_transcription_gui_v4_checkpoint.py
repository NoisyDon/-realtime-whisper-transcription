#!/usr/bin/env python3
"""
Real-Time System Audio Transcription with OpenAI Whisper - GUI Version
========================================================================

INSTALLATION REQUIREMENTS:
Run these commands to install dependencies:

pip install git+https://github.com/openai/whisper.git
pip install torch
pip install PyAudioWPatch
pip install numpy

USAGE:
python realtime_transcription_gui.py

GUI Features:
- Real-time transcription display
- Performance statistics
- Start/Pause/Resume/Clear controls
- Copy to clipboard

NOTE: This script captures and transcribes system audio (computer speakers output),
not microphone input. It uses Windows WASAPI loopback mode.

FEATURES:
- Native 16kHz audio processing with edge trimming
- Hallucination reduction with optimized Whisper parameters
- Real-time system audio transcription
- Simple GUI interface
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

# Hide console window on Windows
if os.name == 'nt':
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32
        SW_HIDE = 0
        hWnd = kernel32.GetConsoleWindow()
        if hWnd:
            user32.ShowWindow(hWnd, SW_HIDE)
    except:
        pass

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

class SystemAudioCapture:
    """Handles real-time system audio capture using WASAPI loopback."""
    
    def __init__(self, target_sample_rate: int = SAMPLE_RATE):
        self.target_sample_rate = target_sample_rate
        self.stream = None
        self.pyaudio_instance = None
        self.running = False
        self.loopback_device = None
        self.system_sample_rate = None
        
    def _find_loopback_device(self):
        """Find and configure WASAPI loopback device."""
        try:
            self.pyaudio_instance = pyaudio.PyAudio()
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
    
    def start(self):
        """Start system audio capture."""
        try:
            self._find_loopback_device()
            system_frame_size = int(self.system_sample_rate * FRAME_MS / 1000)
            self.stream = self.pyaudio_instance.open(
                format=pyaudio.paInt16, channels=2, rate=self.system_sample_rate,
                input=True, input_device_index=self.loopback_device["index"],
                frames_per_buffer=system_frame_size
            )
            self.running = True
            return True
        except Exception as e:
            raise RuntimeError(f"Error starting system audio capture: {e}")
    
    def stop(self):
        """Stop system audio capture with crash protection."""
        self.running = False
        if self.stream:
            try:
                if self.stream.is_active(): self.stream.stop_stream()
                self.stream.close()
            except Exception as e: print(f"Error stopping stream: {e}")
            finally: self.stream = None
        
        if self.pyaudio_instance:
            try: self.pyaudio_instance.terminate()
            except Exception as e: print(f"Error terminating PyAudio: {e}")
            finally: self.pyaudio_instance = None
    
    def get_audio_data(self) -> Optional[np.ndarray]:
        """Get audio data from system (blocking read)."""
        if not self.running or not self.stream: return None
        try:
            system_frame_size = int(self.system_sample_rate * FRAME_MS / 1000)
            data = self.stream.read(system_frame_size, exception_on_overflow=False)
            return self._process_audio_chunk(data)
        except Exception as e:
            if self.running: print(f"Error reading system audio: {e}")
            return None

class VoiceActivityDetector:
    """Simple energy-based Voice Activity Detection."""
    def __init__(self, energy_threshold: float = 0.01):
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

def resource_path(relative_path):
    try: base_path = sys._MEIPASS
    except Exception: base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class WhisperTranscriber:
    """OpenAI Whisper transcription engine."""
    def __init__(self, model_name: str = "tiny"):
        try:
            model_path = resource_path(f"models/{model_name}.pt")
            self.model = whisper.load_model(model_path)
        except Exception as e:
            raise RuntimeError(f"Error loading Whisper model: {e}")
    
    def transcribe_chunk(self, audio_chunk: np.ndarray) -> str:
        try:
            if audio_chunk.dtype != np.float32:
                audio_chunk = audio_chunk.astype(np.float32) / 32767.0
            
            audio_chunk = np.clip(audio_chunk, -1.0, 1.0)
            
            if len(audio_chunk) < int(SAMPLE_RATE * 0.5):
                return ""
            
            result = self.model.transcribe(audio_chunk, language="en", task="transcribe", verbose=False, condition_on_previous_text=False)
            return result["text"].strip()
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""

class TranscriptionGUI:
    """GUI for real-time transcription."""
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Real-Time Transcription")
        self.root.geometry("800x600")
        
        self.audio_capture = None
        self.vad = VoiceActivityDetector()
        self.chunker = SilenceDrivenChunker(self.vad)
        self.transcriber = None
        
        self.transcription_queue = queue.Queue()
        self.running = False
        self.paused = False
        self.transcription_thread = None
        self.audio_thread = None
        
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
        
        self.pause_resume_button = ttk.Button(button_frame, text="Pause", command=self.toggle_pause_resume, state=tk.DISABLED)
        self.pause_resume_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(button_frame, text="Clear", command=self.clear_transcription)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        self.copy_button = ttk.Button(button_frame, text="Copy", command=self.copy_to_clipboard)
        self.copy_button.pack(side=tk.LEFT, padx=5)
        
    def start_transcription(self):
        try:
            self.audio_capture = SystemAudioCapture()
            self.transcriber = WhisperTranscriber()
            self.audio_capture.start()
            
            self.running = True
            self.paused = False
            
            self.transcription_thread = threading.Thread(target=self._transcription_worker, daemon=True)
            self.audio_thread = threading.Thread(target=self._audio_worker, daemon=True)
            self.transcription_thread.start()
            self.audio_thread.start()
            
            self.start_button.config(state=tk.DISABLED)
            self.pause_resume_button.config(state=tk.NORMAL, text="Pause")
            self.status_var.set("Status: Running")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start transcription: {e}")

    def stop_transcription(self):
        if not self.running: return
        self.running = False
        self.paused = False

        if self.audio_capture: self.audio_capture.stop()
        
        if self.audio_thread: self.audio_thread.join(timeout=1.0)
        if self.transcription_thread: self.transcription_thread.join(timeout=1.0)

        self.start_button.config(state=tk.NORMAL)
        self.pause_resume_button.config(state=tk.DISABLED, text="Pause")
        self.status_var.set("Status: Stopped")

        # Reset stats and state
        self.chunker = SilenceDrivenChunker(self.vad)
        while not self.transcription_queue.empty():
            try: self.transcription_queue.get_nowait()
            except queue.Empty: continue

    def clear_transcription(self):
        self.stop_transcription()
        self.text_area.delete(1.0, tk.END)
        self.status_var.set("Status: Cleared and Stopped")

    def toggle_pause_resume(self):
        self.paused = not self.paused
        if self.paused:
            self.pause_resume_button.config(text="Resume")
            self.status_var.set("Status: Paused")
        else:
            self.pause_resume_button.config(text="Pause")
            self.status_var.set("Status: Running")
    
    def copy_to_clipboard(self):
        text = self.text_area.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_var.set("Status: Copied")
            self.root.after(2000, lambda: self.status_var.set("Status: Paused" if self.paused else "Status: Running"))
    
    def append_transcription(self, text):
        self.text_area.insert(tk.END, f"{text} ")
        self.text_area.see(tk.END)
    
    def _audio_worker(self):
        while self.running:
            if not self.paused:
                try:
                    audio_data = self.audio_capture.get_audio_data()
                    if audio_data is not None:
                        chunk = self.chunker.add_frame(audio_data)
                        if chunk is not None: self.transcription_queue.put(chunk)
                except Exception as e: print(f"Audio worker error: {e}")
            time.sleep(0.01)
    
    def _transcription_worker(self):
        while self.running:
            if not self.paused:
                try:
                    chunk = self.transcription_queue.get(timeout=0.5)
                    text = self.transcriber.transcribe_chunk(chunk)
                    if text: self.root.after(0, self.append_transcription, text)
                    self.transcription_queue.task_done()
                except queue.Empty: continue
                except Exception as e: print(f"Transcription worker error: {e}")
            time.sleep(0.01)
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    def on_closing(self):
        self.stop_transcription()
        self.root.destroy()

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
