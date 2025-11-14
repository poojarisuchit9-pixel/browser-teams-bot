"""
Audio Recorder
Handles recording audio from the system during Teams meetings
"""

import sounddevice as sd
import soundfile as sf
import numpy as np
import logging
from pathlib import Path
from typing import Optional
import threading
import queue
from datetime import datetime

logger = logging.getLogger(__name__)


class AudioRecorder:
    """Records system audio during meetings"""

    def __init__(self, config: dict):
        """
        Initialize audio recorder

        Args:
            config: Configuration dictionary
        """
        self.config = config
        audio_config = config.get('audio', {}).get('recording', {})

        self.sample_rate = audio_config.get('sample_rate', 16000)
        self.channels = audio_config.get('channels', 1)
        self.chunk_size = audio_config.get('chunk_size', 1024)
        self.output_dir = Path(audio_config.get('output_directory', './data/recordings'))

        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.recording_thread: Optional[threading.Thread] = None
        self.current_file: Optional[Path] = None
        self.stream: Optional[sd.InputStream] = None

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Audio recorder initialized: {self.sample_rate}Hz, {self.channels} channel(s)")

    def start_recording(self, session_id: str) -> Path:
        """
        Start recording audio

        Args:
            session_id: Unique identifier for this recording session

        Returns:
            Path to the output file
        """
        if self.is_recording:
            logger.warning("Recording already in progress")
            return self.current_file

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"interview_{session_id}_{timestamp}.wav"
        self.current_file = self.output_dir / filename

        logger.info(f"Starting recording: {self.current_file}")

        # Clear the queue
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break

        # Start recording
        self.is_recording = True

        # Start recording thread
        self.recording_thread = threading.Thread(target=self._recording_worker)
        self.recording_thread.daemon = True
        self.recording_thread.start()

        # Start audio stream
        self._start_stream()

        logger.info("Recording started successfully")
        return self.current_file

    def _start_stream(self):
        """Start the audio input stream"""
        try:
            def audio_callback(indata, frames, time_info, status):
                """Callback for audio stream"""
                if status:
                    logger.warning(f"Audio stream status: {status}")
                if self.is_recording:
                    # Add audio data to queue
                    self.audio_queue.put(indata.copy())

            # Create and start stream
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                callback=audio_callback,
                blocksize=self.chunk_size
            )
            self.stream.start()
            logger.info("Audio stream started")

        except Exception as e:
            logger.error(f"Failed to start audio stream: {e}")
            logger.error("Note: You may need to configure virtual audio devices to capture system audio")

    def _recording_worker(self):
        """Worker thread that writes audio data to file"""
        audio_data = []

        try:
            while self.is_recording or not self.audio_queue.empty():
                try:
                    # Get audio chunk from queue
                    chunk = self.audio_queue.get(timeout=0.1)
                    audio_data.append(chunk)
                except queue.Empty:
                    continue

            # Write all collected audio to file
            if audio_data:
                combined_audio = np.concatenate(audio_data, axis=0)
                sf.write(
                    str(self.current_file),
                    combined_audio,
                    self.sample_rate
                )
                logger.info(f"Audio saved: {self.current_file} ({len(audio_data)} chunks)")

        except Exception as e:
            logger.error(f"Error in recording worker: {e}")

    def stop_recording(self) -> Optional[Path]:
        """
        Stop recording audio

        Returns:
            Path to the recorded file
        """
        if not self.is_recording:
            logger.warning("No recording in progress")
            return None

        logger.info("Stopping recording...")
        self.is_recording = False

        # Stop stream
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        # Wait for recording thread to finish
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join(timeout=5)

        logger.info(f"Recording stopped: {self.current_file}")
        return self.current_file

    def get_available_devices(self) -> list:
        """
        Get list of available audio input devices

        Returns:
            List of device information dictionaries
        """
        try:
            devices = sd.query_devices()
            input_devices = []

            for idx, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    input_devices.append({
                        'index': idx,
                        'name': device['name'],
                        'channels': device['max_input_channels'],
                        'sample_rate': device['default_samplerate']
                    })

            logger.info(f"Found {len(input_devices)} input devices")
            return input_devices

        except Exception as e:
            logger.error(f"Failed to query audio devices: {e}")
            return []

    def set_input_device(self, device_index: int):
        """
        Set the input device to use for recording

        Args:
            device_index: Index of the device to use
        """
        try:
            sd.default.device = device_index
            logger.info(f"Set input device to index: {device_index}")
        except Exception as e:
            logger.error(f"Failed to set input device: {e}")

    def get_recording_duration(self) -> float:
        """
        Get the duration of the current recording

        Returns:
            Duration in seconds
        """
        if self.current_file and self.current_file.exists():
            try:
                info = sf.info(str(self.current_file))
                return info.duration
            except:
                return 0.0
        return 0.0
