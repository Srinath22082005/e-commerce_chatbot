"""
=================================================================
__init__.py FILES FOR ALL DIRECTORIES
=================================================================

These files make Python treat directories as packages.
Some are empty, some have imports for easier access.

=================================================================
FILE 1: backend/__init__.py
=================================================================
"""
# backend/__init__.py
"""
Backend package for E-Commerce Chatbot
Contains API, database, RAG pipeline, and utilities
"""

from .config import (
    DATABASE_URL,
    OPENAI_API_KEY,
    EMBEDDING_MODEL,
    SUPPORT_EMAIL
)

__version__ = "1.0.0"
__all__ = [
    "DATABASE_URL",
    "OPENAI_API_KEY",
    "EMBEDDING_MODEL",
    "SUPPORT_EMAIL"
]


"""
=================================================================
FILE 2: database/__init__.py
=================================================================
"""
# database/__init__.py
"""
Database package for E-Commerce Chatbot
Handles database initialization and operations
"""

__version__ = "1.0.0"


"""
=================================================================
FILE 3: frontend/__init__.py (OPTIONAL - not required but good practice)
=================================================================
"""
# frontend/__init__.py
"""
Frontend package for E-Commerce Chatbot
Streamlit-based user interface
"""

__version__ = "1.0.0"


"""
=================================================================
FILE 4: knowledge_base/__init__.py (OPTIONAL - not required)
=================================================================
"""
# knowledge_base/__init__.py
"""
Knowledge base package
Contains text documents for RAG retrieval
"""

__version__ = "1.0.0"


"""
=================================================================
QUICK CREATION COMMANDS
=================================================================

# Create all __init__.py files at once:

# For Linux/Mac:
touch backend/__init__.py
touch database/__init__.py
touch frontend/__init__.py
touch knowledge_base/__init__.py

# For Windows (PowerShell):
New-Item backend\__init__.py -ItemType File
New-Item database\__init__.py -ItemType File
New-Item frontend\__init__.py -ItemType File
New-Item knowledge_base\__init__.py -ItemType File

# For Windows (Command Prompt):
type nul > backend\__init__.py
type nul > database\__init__.py
type nul > frontend\__init__.py
type nul > knowledge_base\__init__.py


=================================================================
WHICH FILES ARE REQUIRED VS OPTIONAL
=================================================================

REQUIRED (Python won't work without these):
✅ backend/__init__.py       - REQUIRED for imports
✅ database/__init__.py      - REQUIRED for imports

OPTIONAL (but recommended):
⚪ frontend/__init__.py      - Not needed (single file)
⚪ knowledge_base/__init__.py - Not needed (data files only)


=================================================================
MINIMAL VERSION (If you want empty files)
=================================================================

If you prefer empty __init__.py files, just create them with:

# backend/__init__.py
# (empty file)

# database/__init__.py  
# (empty file)

That's perfectly fine! The enhanced versions above just add 
documentation and version info.
"""