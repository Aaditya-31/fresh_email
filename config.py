import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

class Settings:
    """
    Simple configuration settings for the Email Priority Reminder Agent.
    """
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "qwen/qwen3-32b")

    @property
    def is_groq_configured(self) -> bool:
        """
        Determines whether a valid Groq API Key has been supplied.
        """
        return bool(self.GROQ_API_KEY and len(self.GROQ_API_KEY.strip()) > 10 and self.GROQ_API_KEY != "your_groq_api_key_here")

# Initialize globally accessible settings
settings = Settings()
