"""Configuration for the LLM Council."""

import os
from dotenv import load_dotenv

load_dotenv()

# ============================================
# API Keys
# ============================================
MOONSHOT_API_KEY = os.getenv("MOONSHOT_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")

# ============================================
# Council Models Configuration
# ============================================
COUNCIL_MODELS = [
    "moonshotai/kimi-k2-thinking",
    "google/gemini-2.5-pro",
    "deepseek/deepseek-chat",
]

# Chairman model
CHAIRMAN_MODEL = "google/gemini-2.5-pro"

# ============================================
# API Endpoints Configuration
# ============================================
API_ENDPOINTS = {
    "moonshotai": {
        "base_url": "https://api.moonshot.cn/v1/chat/completions",
        "api_key": MOONSHOT_API_KEY,
        "auth_header": "Authorization",
        "auth_format": "Bearer {api_key}",
        "model_mapping": {
            "kimi-k2-thinking": "kimi-k2-thinking",
            "kimi-k2-0905": "kimi-k2-0905-preview",
            "kimi-k2-0711": "kimi-k2-0711-preview",
        },
    },
    "google": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "api_key": GEMINI_API_KEY,
        "auth_header": "x-goog-api-key",
        "auth_format": "{api_key}",
        "model_mapping": {
            "gemini-2.5-pro": "gemini-2.5-pro",
            "gemini-2.5-flash": "gemini-2.5-flash",
            "gemini-2.5-flash-lite": "gemini-2.5-flash-lite",
        },
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1/chat/completions",
        "api_key": DEEPSEEK_API_KEY,
        "auth_header": "Authorization",
        "auth_format": "Bearer {api_key}",
        "model_mapping": {
            "deepseek-chat": "deepseek-chat",
            "deepseek-reasoner": "deepseek-reasoner",
        },
    },
}

# ============================================
# OpenRouter Configuration
# ============================================
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# ============================================
# Data Storage Configuration
# ============================================
DATA_DIR = "data/conversations"