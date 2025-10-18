"""
Интеграция с SAFE (Search-Augmented Factuality Evaluator)
"""
import logging
import sys
import os
from typing import Dict, Any, List, Optional
from pathlib import Path

import safe_config
from free_alternatives import FreeFactChecker, OllamaIntegration

# Настраиваем путь к long-form-factuality
project_root = Path(__file__).parent.parent
longfact_path = project_root / "long-form-factuality"
sys.path.insert(0, str(longfact_path))

try:
    # Импорты из SAFE
    from common import modeling
    from common import shared_config
    from eval.safe import search_augmented_factuality_eval
    from eval.safe import config as safe_config_module
    
    # Настройка API ключей в shared_config SAFE
    shared_config.openai_api_key = safe_config.OPENAI_API_KEY
    shared_config.serper_api_key = safe_config.SERPER_API_KEY
    
    # Настройка конфигурации SAFE
    safe_config_module.model_short = safe_config.SAFE_MODEL
    safe_config_module.model_temp = safe_config.SAFE_TEMPERATURE
    safe_config_module.max_tokens = safe_config.SAFE_MAX_TOKENS
    safe_config_module.max_steps = safe_config.SAFE_MAX_STEPS
    safe_config_module.max_retries = safe_config.SAFE_MAX_RETRIES
    safe_config_module.num_searches = safe_config.SAFE_NUM_SEARCHES
    safe_config_module.debug_safe = safe_config.SAFE_DEBUG
    
    SAFE_AVAILABLE = True
    
except ImportError as e:
    logging.warning(f"SAFE не доступен: {e}")
    SAFE_AVAILABLE = False

logger = logging.getLogger(__name__)

class SAFEEvaluator:
    """Обёртка для SAFE (Search-Augmented Factuality Evaluator) с бесплатными альтернативами"""
    
    def __init__(self):
        self.model = None
        self.free_checker = FreeFactChecker()
        self.ollama = OllamaIntegration(safe_config.OLLAMA_URL)
        
        # Проверяем доступность различных методов
        self.ollama_available = self.ollama.is_available()
        
        if SAFE_AVAILABLE and not safe_config.USE_FREE_ALTERNATIVES:
            try:
                self.model = modeling.Model(config_path=None, model_name=safe_config_module.model)
                logger.info(f"SAFE инициализирован с моделью: {safe_config.SAFE_MODEL}")
            except Exception as e:
                logger.error(f"Ошибка инициализации SAFE модели: {e}")
                self.model = None
        
        # Логируем доступные методы
        methods = []
        if self.model:
            methods.append("SAFE")
        if self.ollama_available:
            methods.append("Ollama")
        methods.append("Free (Wikipedia/DuckDuckGo)")
        
        logger.info(f"Доступные методы проверки: {', '.join(methods)}")
    
    def is_available(self) -> bool:
        """Проверяет, доступен ли хотя бы один метод проверки"""
        return (SAFE_AVAILABLE and self.model is not None) or self.ollama_available or True  # Free всегда доступен
    
    def evaluate_text(self, text: str, lang: str = "ru", max_claims: int = 7) -> Dict[str, Any]:
        """
        Оценивает достоверность текста с помощью SAFE
        
        Args:
            text: Текст для проверки
            lang: Язык текста (пока не используется в SAFE)
            max_claims: Максимальное количество утверждений
            
        Returns:
            Словарь с результатами анализа
        """
        try:
            # Выбираем метод проверки по приоритету
            
            # 1. Если доступен SAFE и не принудительно используем бесплатные альтернативы
            if (SAFE_AVAILABLE and self.model is not None and 
                not safe_config.USE_FREE_ALTERNATIVES and 
                safe_config.OPENAI_API_KEY and safe_config.SERPER_API_KEY):
                
                logger.info("Используем SAFE для анализа")
                return self._evaluate_with_safe(text, lang, max_claims)
            
            # 2. Если доступен Ollama и предпочитаем его
            elif self.ollama_available and safe_config.PREFER_OLLAMA:
                logger.info("Используем Ollama для анализа")
                return self._evaluate_with_ollama(text, lang, max_claims)
            
            # 3. Используем бесплатные альтернативы
            else:
                logger.info("Используем бесплатные методы для анализа")
                return self.free_checker.evaluate_text(text, lang, max_claims)
            
        except Exception as e:
            logger.error(f"Ошибка при анализе: {e}")
            return self.free_checker.evaluate_text(text, lang, max_claims)
    
    def _evaluate_with_safe(self, text: str, lang: str, max_claims: int) -> Dict[str, Any]:
        """Анализ с помощью оригинального SAFE"""
        # SAFE ожидает prompt и response, но у нас только текст
        prompt = "Проверьте следующую информацию на достоверность:"
        response = text
        
        # Запуск SAFE
        safe_result = search_augmented_factuality_eval.main(
            prompt=prompt,
            response=response, 
            rater=self.model
        )
        
        # Преобразуем результат SAFE в наш формат
        return self._convert_safe_result(safe_result, max_claims)
    
    def _evaluate_with_ollama(self, text: str, lang: str, max_claims: int) -> Dict[str, Any]:
        """Анализ с помощью локальной модели Ollama"""
        try:
            # Извлекаем утверждения с помощью Ollama
            claims_list = self.ollama.extract_claims(text)
            
            if not claims_list:
                # Fallback на простое извлечение
                return self.free_checker.evaluate_text(text, lang, max_claims)
            
            # Проверяем каждое утверждение через бесплатные источники
            verified_claims = []
            sources = []
            
            for claim_text in claims_list[:max_claims]:
                claim_result = self.free_checker._verify_claim_free(claim_text, lang)
                verified_claims.append(claim_result)
                
                # Добавляем источники
                for evidence in claim_result.get('evidence', []):
                    if evidence['url'] not in [s['url'] for s in sources]:
                        sources.append({
                            'url': evidence['url'],
                            'title': evidence.get('title', 'Source'),
                            'reliability': 0.7
                        })
            
            confidence = self.free_checker._calculate_confidence(verified_claims)
            
            return {
                'confidence': confidence,
                'claims': verified_claims,
                'sources': sources
            }
            
        except Exception as e:
            logger.error(f"Ошибка Ollama анализа: {e}")
            return self.free_checker.evaluate_text(text, lang, max_claims)
    
    def _convert_safe_result(self, safe_result: Dict[str, Any], max_claims: int) -> Dict[str, Any]:
        """Преобразует результат SAFE в формат нашего API"""
        
        claims = []
        sources = []
        
        # Извлекаем проверенные утверждения
        checked_statements = safe_result.get('checked_statements', [])
        
        for i, statement in enumerate(checked_statements[:max_claims]):
            # Получаем статус утверждения
            if statement.get('relevance_data', {}).get('relevance_label') == search_augmented_factuality_eval.IRRELEVANT_LABEL:
                status = "not_found"
            elif statement.get('rate_data', {}).get('final_answer') == search_augmented_factuality_eval.SUPPORTED_LABEL:
                status = "supported"
            elif statement.get('rate_data', {}).get('final_answer') == search_augmented_factuality_eval.NOT_SUPPORTED_LABEL:
                status = "refuted"
            else:
                status = "weak"
            
            # Извлекаем доказательства
            evidence = []
            rate_data = statement.get('rate_data', {})
            if rate_data and 'search_results' in rate_data:
                for result in rate_data['search_results'][:3]:  # Первые 3 источника
                    evidence.append({
                        "url": result.get('url', ''),
                        "quote": result.get('snippet', '')[:200]  # Ограничиваем длину цитаты
                    })
                    
                    # Добавляем в общий список источников
                    if result.get('url') and result.get('url') not in [s['url'] for s in sources]:
                        sources.append({
                            "url": result.get('url', ''),
                            "title": result.get('title', 'Источник'),
                            "reliability": 0.7  # Базовая оценка надёжности
                        })
            
            claims.append({
                "text": statement.get('self_contained_atomic_fact', statement.get('atomic_fact', 'Утверждение')),
                "status": status,
                "evidence": evidence
            })
        
        # Определяем общую достоверность
        supported_count = sum(1 for c in claims if c['status'] == 'supported')
        total_count = len(claims)
        
        if total_count == 0:
            confidence = "low"
        elif supported_count / total_count >= 0.8:
            confidence = "high"
        elif supported_count / total_count >= 0.5:
            confidence = "medium"
        else:
            confidence = "low"
        
        return {
            "confidence": confidence,
            "claims": claims,
            "sources": sources
        }
