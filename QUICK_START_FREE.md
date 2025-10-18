# 🚀 Быстрый старт FactChecker (100% бесплатно)

## ✅ Что уже готово

Вы только что настроили полнофункциональную систему проверки фактов **без каких-либо API ключей!**

## 🏃‍♂️ Запуск за 30 секунд

### 1. Запустите Backend
```bash
cd safe-api
uvicorn main:app --reload
```
✅ Сервер запущен на http://localhost:8000

### 2. Установите расширение
```bash
cd extension
npm install    # Если еще не делали
npm run build  # Если еще не делали
```

Затем в Chrome:
1. Откройте `chrome://extensions/`
2. Включите "Developer mode" 
3. Нажмите "Load unpacked"
4. Выберите папку `extension/dist`

✅ Расширение установлено!

### 3. Попробуйте!

1. Откройте любую веб-страницу
2. Выделите текст (минимум 10 символов)
3. Нажмите "📊 Проверить факты"
4. Получите результат с проверкой по Wikipedia!

## 🧪 Тест API вручную

```bash
# Проверьте что API работает
curl http://localhost:8000/health

# Протестируйте проверку фактов
curl -X POST "http://localhost:8000/safe/eval" \
  -H "Content-Type: application/json" \
  -d '{"text": "Париж - столица Франции", "lang": "ru", "max_claims": 3}'
```

## 🎯 Что работает бесплатно

- ✅ **Извлечение утверждений** из текста
- ✅ **Поиск в Wikipedia** (300+ языков)  
- ✅ **Поиск в DuckDuckGo** (мгновенные ответы)
- ✅ **Анализ достоверности** на основе найденных источников
- ✅ **Браузерное расширение** с красивым UI

## ⚡ Улучшения (опционально)

### Локальная AI модель (лучшее извлечение утверждений)
```bash
# Установите Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Скачайте модель (2-5 GB)
ollama pull llama3.2:3b

# Включите в FactChecker
echo "PREFER_OLLAMA=true" >> safe-api/.env

# Перезапустите сервер
```

### Платные API (максимальное качество)
```bash
# Получите ключи:
# - OpenAI: https://platform.openai.com/api-keys 
# - Serper: https://serper.dev/

# Добавьте в .env:
echo "USE_FREE_ALTERNATIVES=false" >> safe-api/.env
echo "OPENAI_API_KEY=your_key" >> safe-api/.env  
echo "SERPER_API_KEY=your_key" >> safe-api/.env
```

## 🎉 Готово!

Теперь у вас есть полнофункциональная система проверки фактов!

**Что дальше?**
- Попробуйте разные тексты и источники
- Настройте расширение через popup → Settings
- Изучите [FREE_ALTERNATIVES.md](FREE_ALTERNATIVES.md) для деталей
- При проблемах - смотрите логи в консоли браузера и терминале

**Наслаждайтесь проверкой фактов! 🔍✨**

