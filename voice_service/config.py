import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Personal Memory Organizer"""

    # Groq LLM API Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')

    # PostgreSQL Database Configuration
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = int(os.getenv('POSTGRES_PORT', 5432))
    POSTGRES_DB = os.getenv('POSTGRES_DB', 'personal_memory_organizer')
    POSTGRES_USER = os.getenv('POSTGRES_USER', 'postgres')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')

    # Voice Service Configuration
    VOICE_SERVICE_PORT = int(os.getenv('VOICE_SERVICE_PORT', 3000))
    VOICE_SERVICE_HOST = os.getenv('VOICE_SERVICE_HOST', 'localhost')

    # Flutter App Configuration
    FLUTTER_ENV = os.getenv('FLUTTER_ENV', 'development')

    @property
    def DATABASE_URL(self):
        """Generate PostgreSQL connection URL"""
        if self.POSTGRES_PASSWORD:
            return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        return None

    @property
    def VOICE_SERVICE_URL(self):
        """Generate voice service URL"""
        return f"http://{self.VOICE_SERVICE_HOST}:{self.VOICE_SERVICE_PORT}"

# Global configuration instance
config = Config()