"""
Бесплатные альтернативы для OpenAI API и Serper API
"""
import logging
import json
import re
import requests
from typing import Dict, Any, List, Optional
import time

logger = logging.getLogger(__name__)

class FreeFactChecker:
    """Бесплатная альтернатива для проверки фактов без платных API"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'FactChecker/1.0.0 (Educational Use)'
        })
    
    def evaluate_text(self, text: str, lang: str = "ru", max_claims: int = 7) -> Dict[str, Any]:
        """
        Проверяет текст используя бесплатные методы
        """
        try:
            # 1. Извлекаем утверждения простой эвристикой
            claims_data = self._extract_claims_simple(text, max_claims)
            
            # 2. Проверяем каждое утверждение
            verified_claims = []
            sources = []
            
            for claim_text in claims_data:
                claim_result = self._verify_claim_free(claim_text, lang)
                verified_claims.append(claim_result)
                
                # Добавляем источники
                for evidence in claim_result.get('evidence', []):
                    if evidence['url'] not in [s['url'] for s in sources]:
                        sources.append({
                            'url': evidence['url'],
                            'title': evidence.get('title', 'Wikipedia'),
                            'reliability': 0.8  # Wikipedia - высокая надежность
                        })
            
            # 3. Определяем общую достоверность
            confidence = self._calculate_confidence(verified_claims)
            
            return {
                'confidence': confidence,
                'claims': verified_claims,
                'sources': sources
            }
            
        except Exception as e:
            logger.error(f"Ошибка в free evaluation: {e}")
            return self._fallback_response(text)
    
    def _extract_claims_simple(self, text: str, max_claims: int) -> List[str]:
        """Простое извлечение утверждений без LLM"""
        
        # Разбиваем текст на предложения
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        claims = []
        
        for sentence in sentences[:max_claims]:
            # Ищем фактические утверждения (содержащие цифры, даты, имена)
            if any([
                re.search(r'\d+', sentence),  # содержит цифры
                re.search(r'\b(в|году|годах|лет|века|столетия)\b', sentence, re.IGNORECASE),  # содержит временные маркеры
                re.search(r'\b[A-ZА-Я][a-zа-я]+\s[A-ZА-Я][a-zа-я]+\b', sentence),  # содержит имена
                len(sentence) > 30  # достаточно длинное для проверки
            ]):
                claims.append(sentence)
        
        return claims[:max_claims]
    
    def _verify_claim_free(self, claim: str, lang: str) -> Dict[str, Any]:
        """Проверка утверждения через бесплатные источники"""
        
        # Пробуем Wikipedia
        wiki_result = self._search_wikipedia(claim, lang)
        
        if wiki_result['found']:
            return {
                'text': claim,
                'status': 'supported',  # предполагаем поддержку если найдено в Wikipedia
                'evidence': [{
                    'url': wiki_result['url'],
                    'quote': wiki_result['snippet'][:200] + '...',
                    'title': 'Wikipedia'
                }]
            }
        
        # Если не найдено в Wikipedia, пробуем DuckDuckGo Instant Answers
        ddg_result = self._search_duckduckgo_instant(claim)
        
        if ddg_result['found']:
            return {
                'text': claim,
                'status': 'supported',
                'evidence': [{
                    'url': ddg_result.get('url', 'https://duckduckgo.com'),
                    'quote': ddg_result['snippet'][:200] + '...',
                    'title': 'DuckDuckGo'
                }]
            }
        
        # Если ничего не найдено
        return {
            'text': claim,
            'status': 'not_found',
            'evidence': []
        }
    
    def _search_wikipedia(self, query: str, lang: str) -> Dict[str, Any]:
        """Поиск в Wikipedia API (бесплатно)"""
        
        wiki_lang = 'ru' if lang == 'ru' else 'en'
        
        try:
            # Поиск статей
            search_url = f'https://{wiki_lang}.wikipedia.org/api/rest_v1/page/summary/{query}'
            
            response = self.session.get(search_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'found': True,
                    'url': data.get('content_urls', {}).get('desktop', {}).get('page', ''),
                    'snippet': data.get('extract', ''),
                    'title': data.get('title', '')
                }
            
        except Exception as e:
            logger.warning(f"Wikipedia search failed: {e}")
        
        # Fallback: поиск через Wikipedia search API
        try:
            search_params = {
                'action': 'query',
                'format': 'json',
                'list': 'search',
                'srsearch': query,
                'srlimit': 1
            }
            
            search_url = f'https://{wiki_lang}.wikipedia.org/w/api.php'
            response = self.session.get(search_url, params=search_params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['query']['search']:
                    first_result = data['query']['search'][0]
                    page_title = first_result['title']
                    
                    return {
                        'found': True,
                        'url': f'https://{wiki_lang}.wikipedia.org/wiki/{page_title.replace(" ", "_")}',
                        'snippet': first_result.get('snippet', ''),
                        'title': page_title
                    }
            
        except Exception as e:
            logger.warning(f"Wikipedia fallback search failed: {e}")
        
        return {'found': False}
    
    def _search_duckduckgo_instant(self, query: str) -> Dict[str, Any]:
        """Поиск через DuckDuckGo Instant Answer API (бесплатно)"""
        
        try:
            params = {
                'q': query,
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1'
            }
            
            response = self.session.get('https://api.duckduckgo.com/', params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Проверяем абстракт
                if data.get('Abstract'):
                    return {
                        'found': True,
                        'snippet': data['Abstract'],
                        'url': data.get('AbstractURL', 'https://duckduckgo.com')
                    }
                
                # Проверяем определение
                if data.get('Definition'):
                    return {
                        'found': True,
                        'snippet': data['Definition'],
                        'url': data.get('DefinitionURL', 'https://duckduckgo.com')
                    }
                
                # Проверяем ответы
                if data.get('Answer'):
                    return {
                        'found': True,
                        'snippet': data['Answer'],
                        'url': 'https://duckduckgo.com'
                    }
        
        except Exception as e:
            logger.warning(f"DuckDuckGo search failed: {e}")
        
        return {'found': False}
    
    def _calculate_confidence(self, claims: List[Dict]) -> str:
        """Рассчитывает общую достоверность"""
        
        if not claims:
            return 'low'
        
        supported_count = sum(1 for claim in claims if claim['status'] == 'supported')
        total_count = len(claims)
        
        ratio = supported_count / total_count
        
        if ratio >= 0.8:
            return 'high'
        elif ratio >= 0.5:
            return 'medium'
        else:
            return 'low'
    
    def _fallback_response(self, text: str) -> Dict[str, Any]:
        """Аварийный ответ"""
        return {
            'confidence': 'low',
            'claims': [{
                'text': text[:100] + '...',
                'status': 'not_found',
                'evidence': []
            }],
            'sources': []
        }

# Дополнительные бесплатные интеграции

class OllamaIntegration:
    """Интеграция с Ollama для локальных LLM моделей"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def is_available(self) -> bool:
        """Проверяет доступность Ollama"""
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def extract_claims(self, text: str, model: str = "llama3.2") -> List[str]:
        """Извлекает утверждения с помощью локальной модели"""
        
        prompt = f"""
Извлеки конкретные фактические утверждения из следующего текста. 
Верни только список утверждений, каждое с новой строки:

{text}
"""
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                claims_text = result.get('response', '')
                
                # Парсим ответ
                claims = [line.strip() for line in claims_text.split('\n') 
                         if line.strip() and not line.startswith('-')]
                
                return claims[:7]  # максимум 7 утверждений
        
        except Exception as e:
            logger.warning(f"Ollama extraction failed: {e}")
        
        return []

