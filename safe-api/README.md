# FactChecker SAFE API

Backend API для проверки достоверности текста с использованием SAFE (Search-Augmented Factuality Evaluator).

## Установка и запуск

### 1. Установка зависимостей

```bash
# Рекомендуется использовать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или: venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
cp .env.example .env
# Отредактировать .env при необходимости
```

### 3. Запуск сервера

```bash
# Режим разработки с автоперезагрузкой
uvicorn main:app --reload

# Продакшн режим
uvicorn main:app --host 0.0.0.0 --port 8000
```

API будет доступен по адресу: http://localhost:8000

## API Endpoints

### POST `/safe/eval`

Проверка фактов в тексте.

**Запрос:**
```json
{
  "text": "Текст для проверки фактов",
  "lang": "ru",
  "max_claims": 7
}
```

**Ответ:**
```json
{
  "confidence": "high|medium|low",
  "claims": [
    {
      "text": "Проверенное утверждение",
      "status": "supported|weak|refuted|not_found",
      "evidence": [
        {
          "url": "https://source.com",
          "quote": "Цитата из источника"
        }
      ]
    }
  ],
  "sources": [
    {
      "url": "https://source.com",
      "title": "Название источника", 
      "reliability": 0.8
    }
  ],
  "timings_ms": {
    "total": 1500,
    "evaluation": 1200
  }
}
```

### GET `/`
Информация об API

### GET `/health`
Проверка состояния сервиса

## Разработка

### Структура проекта

```
safe-api/
├── main.py              # Основное FastAPI приложение
├── requirements.txt     # Python зависимости
├── .env.example        # Пример конфигурации
└── README.md           # Этот файл
```

### Интеграция с SAFE

После установки зависимостей из `long-form-factuality`, замените `MockSAFE` в `main.py` на реальную интеграцию:

```python
from eval.safe import SAFE

# Создание экземпляра SAFE
safe_evaluator = SAFE(config_path="path/to/safe/config.json")
```

## Лицензия

Код SAFE: Apache-2.0  
Проект FactChecker: Apache-2.0
