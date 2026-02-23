"""
Application configuration.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── HuggingFace ───────────────────────────────────────────────────────────────
HF_TOKEN = os.getenv("HF_TOKEN")
HF_REPO = os.getenv("HF_REPO")
FILE_PREFIX = os.getenv("FILE_PREFIX")
FILE_EXTENSION = os.getenv("FILE_EXTENSION")

# ── Download range (inclusive) ────────────────────────────────────────────────
DOWNLOAD_RANGE_START = int(os.getenv("DOWNLOAD_RANGE_START"))
DOWNLOAD_RANGE_END = int(os.getenv("DOWNLOAD_RANGE_END"))

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# ── API ───────────────────────────────────────────────────────────────────────
API_KEY = os.getenv("API_KEY")
HOST = "0.0.0.0"
PORT = 7860  # HuggingFace Spaces requires 7860
