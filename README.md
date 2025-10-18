# FactChecker

Браузерное расширение для проверки достоверности выделенного текста с использованием SAFE (Search-Augmented Factuality Evaluator).

## Архитектура

- **extension/**: Chrome/Firefox расширение (Manifest V3, TypeScript)
- **safe-api/**: Backend API (Python FastAPI + SAFE)

## 🚀 Быстрый старт (100% бесплатно!)

### 1. Backend (safe-api) - Бесплатная версия
```bash
cd safe-api

# Установка зависимостей
pip install -r requirements.txt

# Создание конфигурации (по умолчанию использует бесплатные API!)
cp .env.example .env

# Запуск сервера - никаких API ключей не нужно!
uvicorn main:app --reload
```

✅ **Работает сразу из коробки** с Wikipedia и DuckDuckGo API!

API будет доступен по адресу: http://localhost:8000

### 🆙 Улучшенная версия с локальной AI

```bash
# Дополнительно установите Ollama для лучшего качества
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.2:3b

# Включите Ollama в конфигурации
echo "PREFER_OLLAMA=true" >> safe-api/.env
```

📖 **Подробнее о бесплатных альтернативах:** [FREE_ALTERNATIVES.md](FREE_ALTERNATIVES.md)

### 2. Extension
```bash
cd extension

# Установка зависимостей
npm install

# Сборка расширения
npm run build

# Упаковка в zip для публикации
npm run package
```

#### Установка расширения в браузер:
1. Откройте Chrome → Управление расширениями
2. Включите "Режим разработчика"  
3. Нажмите "Загрузить распакованное расширение"
4. Выберите папку `extension/dist`

## 💰 Стоимость

| Версия | Стоимость | Качество | Что нужно |
|--------|-----------|----------|-----------|
| **Бесплатная** | 🆓 $0 | ⭐⭐⭐ | Только интернет |
| **+ Ollama** | 🆓 $0 | ⭐⭐⭐⭐ | 4GB+ RAM |
| **+ OpenAI API** | 💰 ~$0.20/запрос | ⭐⭐⭐⭐⭐ | API ключи |

**Рекомендация:** Начните с бесплатной версии!

## API

- **POST** `/safe/eval` - проверка фактов в тексте

## 📚 Документация

- **[FREE_ALTERNATIVES.md](FREE_ALTERNATIVES.md)** - Подробные инструкции по бесплатным альтернативам
- **[safe-api/README.md](safe-api/README.md)** - Документация backend API  
- **[extension/README.md](extension/README.md)** - Документация браузерного расширения

## Лицензия

- Код SAFE: Apache-2.0
- Материалы: CC-BY 4.0
