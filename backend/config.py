import os
from dotenv import load_dotenv

load_dotenv()

# Google Gemini API Key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Server
PORT = int(os.getenv("PORT", "8000"))

# Directories
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
CHROMA_DIR = os.getenv("CHROMA_DIR", "chroma_db")

# Model Configuration
LLM_MODEL = "gemini-3.1-flash-lite-preview"
EMBEDDING_MODEL = "models/gemini-embedding-2-preview"

# Chunking Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Ensure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHROMA_DIR, exist_ok=True)


def require_google_api_key() -> str:
    if GOOGLE_API_KEY:
        return GOOGLE_API_KEY

    raise RuntimeError(
        "GOOGLE_API_KEY is not set. Add it to backend/.env before using upload or chat endpoints."
    )
