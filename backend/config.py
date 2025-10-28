"""
Configuration settings for the chatbot application
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", str(BASE_DIR / "vector_store"))

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ecommerce.db")

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Embedding Model
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Application Settings
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MAX_HISTORY_LENGTH = int(os.getenv("MAX_HISTORY_LENGTH", "5"))

# Support Settings
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "support@example.com")
SUPPORT_WEBHOOK_URL = os.getenv("SUPPORT_WEBHOOK_URL", "")

# RAG Settings
RETRIEVAL_TOP_K = 3
SIMILARITY_THRESHOLD = 0.5
MAX_CONTEXT_LENGTH = 2000

# LLM Settings
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 500
LLM_MODEL = "gpt-3.5-turbo"  # or "gpt-4" for better results

# Response templates
ESCALATION_MESSAGE = (
    "I apologize, but I'm unable to fully assist with your request. "
    "I've escalated this to our customer support team. "
    "You can also reach us at {email}. Ticket ID: {ticket_id}"
)

CLARIFICATION_MESSAGE = (
    "I need a bit more information to help you. {question}"
)