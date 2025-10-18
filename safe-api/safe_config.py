"""
Конфигурация для SAFE интеграции
"""
import os
import sys
from pathlib import Path

# Добавляем путь к long-form-factuality в sys.path
project_root = Path(__file__).parent.parent
longfact_path = project_root / "long-form-factuality"
sys.path.insert(0, str(longfact_path))

# API ключи из переменных окружения
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
SERPER_API_KEY = os.getenv("SERPER_API_KEY", "")

# Бесплатные альтернативы
USE_FREE_ALTERNATIVES = os.getenv("USE_FREE_ALTERNATIVES", "true").lower() == "true"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
PREFER_OLLAMA = os.getenv("PREFER_OLLAMA", "false").lower() == "true"

# Настройки SAFE
SAFE_MODEL = "gpt_35_turbo"  # или gpt_4 для лучшего качества
SAFE_TEMPERATURE = 0.1
SAFE_MAX_TOKENS = 512
SAFE_MAX_STEPS = 5
SAFE_MAX_RETRIES = 10
SAFE_NUM_SEARCHES = 3
SAFE_DEBUG = False

# Лимиты для нашего API
MAX_TEXT_LENGTH = 5000
MAX_CLAIMS_DEFAULT = 7
MAX_CLAIMS_LIMIT = 20
