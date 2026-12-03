
import os

import streamlit as st
from dotenv import load_dotenv
from google import genai


# Load local environment variables
load_dotenv()


# Get API key from Streamlit Cloud Secrets first
try:
    GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", "")
except (FileNotFoundError, AttributeError):
    GEMINI_API_KEY = ""

# If not found in Streamlit Secrets, check local .env
GEMINI_API_KEY = GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")


# Check API key
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured.")


# Gemini model
MODEL_NAME = "gemini-3.5-flash-lite"


# Create Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY
)
