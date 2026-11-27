
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Connect to the Agent Joby PostgreSQL database."""

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "agent_joby"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5,
    )
