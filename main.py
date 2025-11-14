#!/usr/bin/env python3
"""
Teams Interview Bot - Main Entry Point
A comprehensive automation tool for conducting interviews via Microsoft Teams
"""

import asyncio
import logging
import sys
import uuid
from pathlib import Path
from datetime import datetime
import argparse

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import ConfigManager
from bot import TeamsBot
from audio import AudioRecorder
from transcription import Transcriber
from interview import InterviewManager, LLMClient
from storage import Database


def setup_logging(config):
    """Setup logging configuration"""
    log_config = config.get('logging', {})
    log_level = getattr(logging, log_config.get('level', 'INFO'))
    log_file = log_config.get('file', './logs/bot.log')

    # Create logs directory
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    # Configure logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

    return logging.getLogger(__name__)


class InterviewBotOrchestrator:
    """Main orchestrator for the interview bot"""

    def __init__(self, config_manager: ConfigManager):
        """
        Initialize the orchestrator

        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.config = config_manager.config
        self.logger = logging.getLogger(__name__)

        # Generate unique session ID
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + str(uuid.uuid4())[:8]

        # Initialize components
        self.bot = None
        self.recorder = None
        self.transcriber = None
        self.interview_manager = None
        self.database = None

        self.logger.info(f"Orchestrator initialized with session ID: {self.session_id}")

    async def initialize(self):
        """Initialize all components"""
        try:
            self.logger.info("Initializing components...")

            # Initialize database
            self.database = Database(self.config)

            # Initialize Teams bot
            self.bot = TeamsBot(self.config)
            await self.bot.initialize()

            # Initialize audio recorder
            self.recorder = AudioRecorder(self.config)

            # Initialize transcriber
            self.transcriber = Transcriber(self.config)

            # Load questions and initialize interview manager
            questions_data = self.config_manager.get_questions()
            self.interview_manager = InterviewManager(self.config, questions_data)

            self.logger.info("All components initialized successfully")
            return True

        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            return False

    async def run(self):
        """Main execution flow"""
        try:
            self.logger.info("=" * 80)
            self.logger.info("Starting Teams Interview Bot")
            self.logger.info(f"Session ID: {self.session_id}")
            self.logger.info("=" * 80)

            # Create session record
            meeting_link = self.config.get('teams.meeting_link', '')
            self.database.create_session(
                self.session_id,
                meeting_link,
                {'position': 'Software Engineer', 'bot_version': '1.0.0'}
            )

            # Step 1: Login to Teams
            self.logger.info("Step 1: Logging in to Teams...")
            email = self.config.get('teams.email')
            password = self.config.get('teams.password')

            if not email or not password:
                self.logger.error("Teams credentials not configured!")
                return False

            login_success = await self.bot.login(email, password)
            if not login_success:
                self.logger.error("Login failed!")
                return False

            self.logger.info("Login successful!")

            # Step 2: Join meeting
            self.logger.info("Step 2: Joining Teams meeting...")

            if not meeting_link:
                self.logger.error("Meeting link not configured!")
                return False

            join_success = await self.bot.join_meeting(meeting_link)
            if not join_success:
                self.logger.error("Failed to join meeting!")
                return False

            self.logger.info("Successfully joined meeting!")

            # Step 3: Start recording
            self.logger.info("Step 3: Starting audio recording...")
            recording_file = self.recorder.start_recording(self.session_id)
            self.logger.info(f"Recording to: {recording_file}")

            # Step 4: Start interview
            self.logger.info("Step 4: Starting interview...")
            await self.interview_manager.start_interview(self.bot)

            # Step 5: Ask questions
            self.logger.info("Step 5: Conducting interview...")
            await self._conduct_interview()

            # Step 6: End interview
            self.logger.info("Step 6: Ending interview...")
            await self.interview_manager.end_interview(self.bot)

            # Step 7: Stop recording
            self.logger.info("Step 7: Stopping recording...")
            await asyncio.sleep(5)  # Wait a bit before stopping
            recording_file = self.recorder.stop_recording()

            # Step 8: Transcribe audio
            self.logger.info("Step 8: Transcribing audio...")
            if recording_file and recording_file.exists():
                transcript_data = self.transcriber.transcribe_file(recording_file, self.session_id)

                if transcript_data:
                    self.logger.info("Transcription completed!")
                    self.database.save_transcript(self.session_id, transcript_data)

                    # Generate summary
                    summary = await self._generate_summary(transcript_data)
                    if summary:
                        self.logger.info("Interview summary generated")
                        self._save_summary(summary)
            else:
                self.logger.warning("No recording file found to transcribe")

            # Step 9: Leave meeting
            self.logger.info("Step 9: Leaving meeting...")
            await self.bot.leave_meeting()

            # Step 10: Save final data
            self.logger.info("Step 10: Saving interview data...")
            self._save_interview_data()

            # Update session status
            duration = self.bot.get_meeting_duration()
            self.database.update_session(
                self.session_id,
                end_time=datetime.now(),
                duration_seconds=duration,
                status='completed'
            )

            self.logger.info("=" * 80)
            self.logger.info("Interview completed successfully!")
            self.logger.info(f"Session ID: {self.session_id}")
            self.logger.info("=" * 80)

            return True

        except Exception as e:
            self.logger.error(f"Error during execution: {e}", exc_info=True)
            self.database.update_session(self.session_id, status='failed')
            return False

    async def _conduct_interview(self):
        """Conduct the interview by asking all questions"""
        question_count = 0
        max_questions = len(self.interview_manager.questions)

        while not self.interview_manager.is_interview_complete():
            question_count += 1
            self.logger.info(f"Asking question {question_count}/{max_questions}...")

            # Ask next question
            question_data = await self.interview_manager.ask_next_question(self.bot)

            if question_data:
                # Save question to database
                self.database.save_question(
                    self.session_id,
                    {
                        'question': question_data.get('question', ''),
                        'question_id': question_data.get('id', ''),
                        'category': question_data.get('category', ''),
                        'is_follow_up': question_data.get('is_follow_up', False),
                        'timestamp': datetime.now().isoformat()
                    }
                )

                # Wait for candidate to respond
                wait_time = question_data.get('time_limit_seconds', 180)
                self.logger.info(f"Waiting {wait_time} seconds for response...")
                await asyncio.sleep(wait_time)

                # In a real scenario, you'd analyze the audio/transcript here
                # to determine when the candidate finished speaking
                # For now, we just wait the full time

        self.logger.info("All questions asked!")

    async def _generate_summary(self, transcript_data: dict) -> str:
        """Generate interview summary using LLM"""
        try:
            llm_client = LLMClient(self.config)

            # Get asked questions
            questions = [q['question'] for q in self.interview_manager.asked_questions]

            # Generate summary
            summary = llm_client.generate_interview_summary(
                transcript_data.get('full_text', ''),
                questions
            )

            return summary

        except Exception as e:
            self.logger.error(f"Failed to generate summary: {e}")
            return None

    def _save_summary(self, summary: str):
        """Save interview summary to file and database"""
        try:
            # Save to file
            summary_dir = Path('./data/reports')
            summary_dir.mkdir(parents=True, exist_ok=True)

            summary_file = summary_dir / f"summary_{self.session_id}.txt"
            with open(summary_file, 'w') as f:
                f.write(f"Interview Summary - Session {self.session_id}\n")
                f.write(f"Generated: {datetime.now().isoformat()}\n")
                f.write("=" * 80 + "\n\n")
                f.write(summary)

            self.logger.info(f"Summary saved: {summary_file}")

            # Save to database
            self.database.save_report(
                self.session_id,
                'summary',
                summary,
                str(summary_file)
            )

        except Exception as e:
            self.logger.error(f"Failed to save summary: {e}")

    def _save_interview_data(self):
        """Save final interview data"""
        try:
            # Get interview summary
            interview_summary = self.interview_manager.get_interview_summary()

            # Save to file
            data_dir = Path('./data/reports')
            data_dir.mkdir(parents=True, exist_ok=True)

            data_file = data_dir / f"interview_data_{self.session_id}.json"

            import json
            with open(data_file, 'w') as f:
                json.dump({
                    'session_id': self.session_id,
                    'timestamp': datetime.now().isoformat(),
                    'interview_summary': interview_summary
                }, f, indent=2)

            self.logger.info(f"Interview data saved: {data_file}")

        except Exception as e:
            self.logger.error(f"Failed to save interview data: {e}")

    async def cleanup(self):
        """Cleanup resources"""
        try:
            self.logger.info("Cleaning up resources...")

            if self.recorder and self.recorder.is_recording:
                self.recorder.stop_recording()

            if self.bot:
                await self.bot.close()

            self.logger.info("Cleanup completed")

        except Exception as e:
            self.logger.error(f"Cleanup error: {e}")


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Teams Interview Bot with Transcription')
    parser.add_argument('--config', type=str, help='Path to config file')
    parser.add_argument('--env', type=str, help='Path to .env file', default='.env')
    parser.add_argument('--list-devices', action='store_true', help='List available audio devices')

    args = parser.parse_args()

    # Load configuration
    config_manager = ConfigManager(env_file=args.env)
    logger = setup_logging(config_manager.config)

    # List audio devices if requested
    if args.list_devices:
        recorder = AudioRecorder(config_manager.config)
        devices = recorder.get_available_devices()

        print("\nAvailable Audio Input Devices:")
        print("-" * 60)
        for device in devices:
            print(f"[{device['index']}] {device['name']}")
            print(f"    Channels: {device['channels']}, Sample Rate: {device['sample_rate']}")
        print()
        return

    # Validate configuration
    if not config_manager.validate():
        logger.error("Invalid configuration. Please check your .env file.")
        sys.exit(1)

    logger.info("Configuration loaded successfully")

    # Create orchestrator
    orchestrator = InterviewBotOrchestrator(config_manager)

    try:
        # Initialize
        if not await orchestrator.initialize():
            logger.error("Initialization failed!")
            sys.exit(1)

        # Run interview
        success = await orchestrator.run()

        if success:
            logger.info("Interview bot completed successfully!")
        else:
            logger.error("Interview bot failed!")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
    finally:
        await orchestrator.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
