"""
Configuration management for Autonomous Personal Organizer
"""

import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_or_create_secret_key():
    """Get secret key from env or create a persistent one"""
    secret_key = os.getenv('SECRET_KEY')
    if not secret_key:
        secret_key_file = Path('.secret_key')
        if secret_key_file.exists():
            with open(secret_key_file, 'r') as f:
                secret_key = f.read().strip()
        else:
            secret_key = secrets.token_hex(32)
            with open(secret_key_file, 'w') as f:
                f.write(secret_key)
            print(f"Generated new secret key in {secret_key_file}")
    return secret_key


class Config:
    """Configuration class for the application"""

    # Flask Configuration
    SECRET_KEY = get_or_create_secret_key()
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB max request size

    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///organizer.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true'

    # AI Configuration (Gemini)
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-pro')
    AI_TEMPERATURE = float(os.getenv('AI_TEMPERATURE', '0.3'))
    MAX_TASK_INPUT_LENGTH = int(os.getenv('MAX_TASK_INPUT_LENGTH', '5000'))
    MAX_TASKS_PER_REQUEST = int(os.getenv('MAX_TASKS_PER_REQUEST', '50'))

    # Legacy OpenAI Configuration (deprecated)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', '0.3'))

    # Rate Limiting
    RATELIMIT_STORAGE_URL = os.getenv('RATELIMIT_STORAGE_URL', 'memory://')
    RATELIMIT_DEFAULT = os.getenv('RATELIMIT_DEFAULT', '100 per hour')
    RATELIMIT_API_PROCESS = os.getenv('RATELIMIT_API_PROCESS', '10 per minute')  # Expensive AI calls

    # Caching
    CACHE_TYPE = os.getenv('CACHE_TYPE', 'SimpleCache')
    CACHE_DEFAULT_TIMEOUT = int(os.getenv('CACHE_DEFAULT_TIMEOUT', '300'))

    # Google Calendar Configuration
    GOOGLE_CREDENTIALS_FILE = Path(os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json'))
    GOOGLE_TOKEN_FILE = Path(os.getenv('GOOGLE_TOKEN_FILE', 'token.pickle'))
    GOOGLE_CALENDAR_ID = os.getenv('GOOGLE_CALENDAR_ID', 'primary')
    GOOGLE_TIMEZONE = os.getenv('GOOGLE_TIMEZONE', 'UTC')

    # File paths (legacy - for migration)
    TASKS_FILE = Path(os.getenv('TASKS_FILE', 'tasks.json'))

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'app.log')
    LOG_MAX_BYTES = int(os.getenv('LOG_MAX_BYTES', '10485760'))  # 10MB
    LOG_BACKUP_COUNT = int(os.getenv('LOG_BACKUP_COUNT', '5'))

    @classmethod
    def validate(cls) -> bool:
        """
        Validate that all required configuration is present.

        Returns:
            True if configuration is valid, False otherwise
        """
        if not cls.GEMINI_API_KEY:
            print("ERROR: GEMINI_API_KEY not found in environment variables")
            print("Please create a .env file with your Google Gemini API key")
            print("Get your free API key from: https://makersuite.google.com/app/apikey")
            print("See .env.example for reference")
            return False

        return True


# Create a singleton instance
config = Config()
