"""
FactChecker SAFE API
Основной модуль FastAPI приложения для проверки фактов
"""
import logging
import time
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Импорт SAFE интеграции
from safe_integration import SAFEEvaluator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="FactChecker SAFE API",
    description="API для проверки достоверности текста с использованием SAFE",
    version="1.0.0"
)

# CORS для браузерного расширения
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене ограничить конкретными доменами
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Модели данных
class EvaluationRequest(BaseModel):
    text: str = Field(..., description="Текст для проверки фактов", min_length=1)
    lang: str = Field("ru", description="Язык текста (ru, en, etc.)")
    max_claims: int = Field(7, description="Максимальное количество утверждений для проверки", ge=1, le=20)

class EvidenceItem(BaseModel):
    url: str = Field(..., description="URL источника")
    quote: str = Field(..., description="Цитата из источника")

class ClaimItem(BaseModel):
    text: str = Field(..., description="Текст утверждения")
    status: str = Field(..., description="Статус: supported|weak|refuted|not_found")
    evidence: List[EvidenceItem] = Field(default_factory=list, description="Список доказательств")

class SourceItem(BaseModel):
    url: str = Field(..., description="URL источника")
    title: str = Field(..., description="Название источника")
    reliability: float = Field(0.0, description="Оценка надежности источника", ge=0.0, le=1.0)

class EvaluationResponse(BaseModel):
    confidence: str = Field(..., description="Общая достоверность: high|medium|low")
    claims: List[ClaimItem] = Field(..., description="Список проверенных утверждений")
    sources: List[SourceItem] = Field(default_factory=list, description="Список источников")
    timings_ms: Dict[str, int] = Field(default_factory=dict, description="Времена выполнения операций")

# Инициализация SAFE
safe_evaluator = SAFEEvaluator()

# Проверка доступности SAFE при запуске
if safe_evaluator.is_available():
    logger.info("SAFE успешно инициализирован")
else:
    logger.warning("SAFE недоступен - будет использоваться fallback режим")

@app.get("/")
async def root():
    """Главная страница API"""
    return {
        "service": "FactChecker SAFE API", 
        "version": "1.0.0",
        "endpoints": ["/safe/eval"]
    }

@app.get("/health")
async def health_check():
    """Проверка состояния сервиса"""
    return {"status": "ok", "timestamp": int(time.time())}

@app.post("/safe/eval", response_model=EvaluationResponse)
async def evaluate_text(request: EvaluationRequest) -> EvaluationResponse:
    """
    Проверка фактов в тексте
    
    Основной эндпоинт для анализа достоверности текста с помощью SAFE
    """
    start_time = time.time()
    
    try:
        logger.info(f"Evaluating text: {request.text[:100]}... (lang={request.lang}, max_claims={request.max_claims})")
        
        # Валидация входных данных
        if len(request.text.strip()) == 0:
            raise HTTPException(status_code=400, detail="Текст не может быть пустым")
        
        if request.max_claims < 1 or request.max_claims > 20:
            raise HTTPException(status_code=400, detail="max_claims должно быть от 1 до 20")
        
        # Вызов SAFE для анализа текста
        evaluation_start = time.time()
        result = safe_evaluator.evaluate_text(
            text=request.text,
            lang=request.lang,
            max_claims=request.max_claims
        )
        evaluation_time = int((time.time() - evaluation_start) * 1000)
        
        # Проверим доступность SAFE для логирования
        safe_status = "SAFE" if safe_evaluator.is_available() else "Fallback"
        
        # Формирование ответа
        total_time = int((time.time() - start_time) * 1000)
        
        response = EvaluationResponse(
            confidence=result["confidence"],
            claims=result["claims"],
            sources=result["sources"],
            timings_ms={
                "total": total_time,
                "evaluation": evaluation_time
            }
        )
        
        logger.info(f"Evaluation completed in {total_time}ms with confidence: {result['confidence']} (using {safe_status})")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during evaluation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Ошибка при анализе текста: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
