import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shortener.db")
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
CODE_LENGTH = 6
