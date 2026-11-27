import os

from dotenv import load_dotenv
from google import genai


# Load environment variables
load_dotenv()


# Get Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# Check API key
if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY was not found in the .env file."
    )


# Gemini model
MODEL_NAME = "gemini-3.5-flash-lite"


# Create Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY
)