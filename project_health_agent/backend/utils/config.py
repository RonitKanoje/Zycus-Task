import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    if not GEMINI_API_KEY:
        import warnings
        warnings.warn("GEMINI_API_KEY is not set in the environment.")

settings = Settings()
