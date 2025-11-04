"""
API Module - LLM Client Library

This module provides reusable LLM client implementations for:
- Cloud providers (OpenRouter, OpenAI) via api_client.py
- Local models (Ollama) via local_client.py

Usage:
    from api import LLM_Api, LLM_Local

    # Cloud API
    client = LLM_Api()

    # Local Ollama (optional, requires ollama package)
    local = LLM_Local()
"""

from .api_client import LLM_Api

# Optional import for local models (requires ollama package)
try:
    from .local_client import LLM_Local
    __all__ = ['LLM_Api', 'LLM_Local']
except ImportError:
    __all__ = ['LLM_Api']
