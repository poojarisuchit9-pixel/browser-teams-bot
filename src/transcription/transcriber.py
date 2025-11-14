"""
Transcription Service
Handles audio transcription using Whisper or other services
"""

import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
import json
from datetime import datetime
import whisper
import torch

logger = logging.getLogger(__name__)


class Transcriber:
    """Transcribes audio files to text"""

    def __init__(self, config: dict):
        """
        Initialize transcriber

        Args:
            config: Configuration dictionary
        """
        self.config = config
        transcription_config = config.get('transcription', {})

        self.service = transcription_config.get('service', 'whisper')
        self.language = transcription_config.get('language', 'en')
        self.output_dir = Path(transcription_config.get('output_directory', './data/transcripts'))

        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize Whisper model
        self.model = None
        if self.service == 'whisper':
            self._initialize_whisper()

        logger.info(f"Transcriber initialized with service: {self.service}")

    def _initialize_whisper(self):
        """Initialize OpenAI Whisper model"""
        try:
            model_name = self.config.get('transcription', {}).get('whisper_model', 'base')

            # Check if CUDA is available
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
            logger.info(f"Loading Whisper model '{model_name}' on device: {device}")

            self.model = whisper.load_model(model_name, device=device)
            logger.info("Whisper model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            logger.error("Transcription will not be available")

    def transcribe_file(self, audio_file: Path, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Transcribe an audio file

        Args:
            audio_file: Path to audio file
            session_id: Session identifier

        Returns:
            Transcription result dictionary
        """
        if not audio_file.exists():
            logger.error(f"Audio file not found: {audio_file}")
            return None

        logger.info(f"Transcribing audio file: {audio_file}")

        try:
            if self.service == 'whisper':
                return self._transcribe_with_whisper(audio_file, session_id)
            else:
                logger.error(f"Unsupported transcription service: {self.service}")
                return None

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return None

    def _transcribe_with_whisper(self, audio_file: Path, session_id: str) -> Dict[str, Any]:
        """
        Transcribe using Whisper

        Args:
            audio_file: Path to audio file
            session_id: Session identifier

        Returns:
            Transcription result
        """
        if not self.model:
            logger.error("Whisper model not initialized")
            return None

        # Transcribe
        result = self.model.transcribe(
            str(audio_file),
            language=self.language,
            verbose=False,
            word_timestamps=True
        )

        # Format the result
        transcript_data = {
            'session_id': session_id,
            'audio_file': str(audio_file),
            'language': result['language'],
            'full_text': result['text'],
            'segments': [],
            'timestamp': datetime.now().isoformat()
        }

        # Process segments
        for segment in result['segments']:
            segment_data = {
                'id': segment['id'],
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip(),
                'words': []
            }

            # Add word-level timestamps if available
            if 'words' in segment:
                for word in segment['words']:
                    segment_data['words'].append({
                        'word': word['word'],
                        'start': word['start'],
                        'end': word['end']
                    })

            transcript_data['segments'].append(segment_data)

        # Save transcript
        self._save_transcript(transcript_data, session_id)

        logger.info(f"Transcription completed: {len(transcript_data['segments'])} segments")
        return transcript_data

    def _save_transcript(self, transcript_data: Dict[str, Any], session_id: str):
        """
        Save transcript to file

        Args:
            transcript_data: Transcript dictionary
            session_id: Session identifier
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transcript_{session_id}_{timestamp}.json"
            filepath = self.output_dir / filename

            with open(filepath, 'w') as f:
                json.dump(transcript_data, f, indent=2)

            logger.info(f"Transcript saved: {filepath}")

            # Also save a plain text version
            text_filename = f"transcript_{session_id}_{timestamp}.txt"
            text_filepath = self.output_dir / text_filename

            with open(text_filepath, 'w') as f:
                f.write(f"Interview Transcript - {session_id}\n")
                f.write(f"Date: {transcript_data['timestamp']}\n")
                f.write("=" * 80 + "\n\n")

                for segment in transcript_data['segments']:
                    timestamp_str = self._format_timestamp(segment['start'])
                    f.write(f"[{timestamp_str}] {segment['text']}\n")

            logger.info(f"Plain text transcript saved: {text_filepath}")

        except Exception as e:
            logger.error(f"Failed to save transcript: {e}")

    def _format_timestamp(self, seconds: float) -> str:
        """
        Format seconds as MM:SS timestamp

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp string
        """
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"

    def transcribe_real_time(self, audio_chunk: bytes) -> Optional[str]:
        """
        Transcribe audio in real-time (streaming)

        Args:
            audio_chunk: Audio data chunk

        Returns:
            Transcribed text
        """
        # Note: Whisper doesn't support real-time streaming well
        # This would require a different service like Azure or Deepgram
        logger.warning("Real-time transcription not fully implemented")
        return None

    def get_transcript_summary(self, transcript_data: Dict[str, Any]) -> str:
        """
        Get a summary of the transcript

        Args:
            transcript_data: Transcript dictionary

        Returns:
            Summary string
        """
        total_duration = 0
        if transcript_data['segments']:
            last_segment = transcript_data['segments'][-1]
            total_duration = last_segment['end']

        summary = f"""
Transcript Summary:
- Session ID: {transcript_data['session_id']}
- Language: {transcript_data['language']}
- Duration: {self._format_timestamp(total_duration)}
- Segments: {len(transcript_data['segments'])}
- Total Words: {len(transcript_data['full_text'].split())}
        """.strip()

        return summary
