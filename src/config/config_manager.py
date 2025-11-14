"""
Configuration Manager
Handles loading and validating configuration from multiple sources
"""

import os
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages application configuration from env files, YAML, and JSON"""

    def __init__(self, env_file: str = ".env", config_file: str = "config/config.yaml"):
        """
        Initialize configuration manager

        Args:
            env_file: Path to .env file
            config_file: Path to YAML configuration file
        """
        self.base_dir = Path(__file__).parent.parent.parent
        self.env_file = self.base_dir / env_file
        self.config_file = self.base_dir / config_file

        # Load environment variables
        load_dotenv(self.env_file)

        # Load YAML configuration
        self.config = self._load_yaml_config()

        # Merge with environment variables
        self._merge_env_vars()

        logger.info("Configuration loaded successfully")

    def _load_yaml_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = yaml.safe_load(f)
                    logger.info(f"Loaded configuration from {self.config_file}")
                    return config or {}
            else:
                logger.warning(f"Config file {self.config_file} not found, using defaults")
                return {}
        except Exception as e:
            logger.error(f"Error loading YAML config: {e}")
            return {}

    def _merge_env_vars(self):
        """Merge environment variables into configuration"""
        # Teams credentials
        self.config.setdefault('teams', {})
        self.config['teams']['email'] = os.getenv('TEAMS_EMAIL', '')
        self.config['teams']['password'] = os.getenv('TEAMS_PASSWORD', '')
        self.config['teams']['meeting_link'] = os.getenv('MEETING_LINK', '')
        self.config['teams']['bot_display_name'] = os.getenv('BOT_DISPLAY_NAME', 'Interview Assistant')

        # MFA configuration
        self.config['teams']['mfa_method'] = os.getenv('MFA_METHOD', 'manual')
        self.config['teams']['mfa_code_source'] = os.getenv('MFA_CODE_SOURCE', 'manual')

        # LLM configuration
        self.config.setdefault('llm', {})
        self.config['llm']['anthropic_api_key'] = os.getenv('ANTHROPIC_API_KEY', '')
        self.config['llm']['claude_model'] = os.getenv('CLAUDE_MODEL', 'claude-3-5-sonnet-20241022')
        self.config['llm']['openai_api_key'] = os.getenv('OPENAI_API_KEY', '')
        self.config['llm']['openai_model'] = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')

        # Transcription configuration
        self.config.setdefault('transcription', {})
        self.config['transcription']['service'] = os.getenv('TRANSCRIPTION_SERVICE', 'whisper')
        self.config['transcription']['whisper_model'] = os.getenv('WHISPER_MODEL', 'base')
        self.config['transcription']['language'] = os.getenv('TRANSCRIPTION_LANGUAGE', 'en')

        # Azure configuration (if applicable)
        self.config['transcription']['azure_key'] = os.getenv('AZURE_SPEECH_KEY', '')
        self.config['transcription']['azure_region'] = os.getenv('AZURE_SPEECH_REGION', '')

        # Database configuration
        self.config.setdefault('storage', {})
        self.config['storage']['type'] = os.getenv('DB_TYPE', 'sqlite')
        self.config['storage']['db_path'] = os.getenv('DB_PATH', './data/interviews.db')
        self.config['storage']['mongodb_uri'] = os.getenv('MONGODB_URI', '')
        self.config['storage']['mongodb_database'] = os.getenv('MONGODB_DATABASE', 'teams_interview_bot')

        # Interview configuration
        self.config.setdefault('interview', {})
        self.config['interview']['questions_file'] = os.getenv('QUESTIONS_FILE', './config/questions.json')
        self.config['interview']['mode'] = os.getenv('INTERVIEW_MODE', 'auto')
        self.config['interview']['enable_follow_up'] = os.getenv('ENABLE_FOLLOW_UP_QUESTIONS', 'true').lower() == 'true'

        # Logging
        self.config.setdefault('logging', {})
        self.config['logging']['level'] = os.getenv('LOG_LEVEL', 'INFO')
        self.config['logging']['file'] = os.getenv('LOG_FILE', './logs/bot.log')

        # Browser configuration
        self.config.setdefault('browser', {})
        self.config['browser']['headless'] = os.getenv('HEADLESS_MODE', 'false').lower() == 'true'

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation

        Args:
            key: Configuration key (e.g., 'teams.email')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    def get_questions(self) -> Dict[str, Any]:
        """Load interview questions from JSON file"""
        questions_file = Path(self.get('interview.questions_file', './config/questions.json'))

        if not questions_file.is_absolute():
            questions_file = self.base_dir / questions_file

        try:
            with open(questions_file, 'r') as f:
                questions = json.load(f)
                logger.info(f"Loaded {len(questions.get('questions', []))} questions")
                return questions
        except FileNotFoundError:
            logger.error(f"Questions file not found: {questions_file}")
            return {"questions": []}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing questions file: {e}")
            return {"questions": []}

    def validate(self) -> bool:
        """
        Validate required configuration

        Returns:
            True if configuration is valid
        """
        required_fields = [
            'teams.email',
            'teams.password',
        ]

        missing_fields = []
        for field in required_fields:
            value = self.get(field)
            if not value:
                missing_fields.append(field)

        if missing_fields:
            logger.error(f"Missing required configuration: {', '.join(missing_fields)}")
            return False

        logger.info("Configuration validation passed")
        return True

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration (with sensitive data masked)"""
        config_copy = self.config.copy()

        # Mask sensitive data
        if 'teams' in config_copy:
            if 'password' in config_copy['teams']:
                config_copy['teams']['password'] = '***MASKED***'

        if 'llm' in config_copy:
            if 'anthropic_api_key' in config_copy['llm']:
                config_copy['llm']['anthropic_api_key'] = '***MASKED***'
            if 'openai_api_key' in config_copy['llm']:
                config_copy['llm']['openai_api_key'] = '***MASKED***'

        return config_copy
