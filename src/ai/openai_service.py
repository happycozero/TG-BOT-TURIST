"""
Интеграция с OpenAI GPT
"""

import os
import json
from typing import List, Dict
from models.attraction import Attraction
from models.user_input import UserInput
from ai.ai_service import AIService


class OpenAIService(AIService):
    """Реализация AIService через OpenAI API"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini"):
        """
        Инициализация
        
        Args:
            api_key: API ключ OpenAI (если None, берется из переменных окружения)
            model: Модель для использования
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        
        if not self.api_key:
            # Если ключа нет, используем простую логику без API
            self.use_api = False
        else:
            self.use_api = True
            try:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
            except ImportError:
                self.use_api = False
    
    async def select_attractions(self, 
                                user_input: UserInput,
                                candidate_attractions: List[Attraction],
                                max_count: int = 5) -> List[Attraction]:
        """Выбирает достопримечательности с помощью AI или простой логики"""
        if not self.use_api:
            return self._select_simple(candidate_attractions, max_count)
        
        try:
            return await self._select_with_ai(user_input, candidate_attractions, max_count)
        except Exception as e:
            print(f"Ошибка при выборе через AI: {e}")
            return self._select_simple(candidate_attractions, max_count)
    
    async def _select_with_ai(self,
                              user_input: UserInput,
                              candidate_attractions: List[Attraction],
                              max_count: int) -> List[Attraction]:
        """Выбор через OpenAI API"""
        import openai
        
        # Формируем список кандидатов для промпта
        candidates_text = "\n".join([
            f"{i+1}. {attr.name} ({attr.category or 'Без категории'}) - {attr.description or 'Нет описания'}"
            for i, attr in enumerate(candidate_attractions[:20])  # Ограничиваем для экономии токенов
        ])
        
        prompt = f"""Ты — дружелюбный AI-гид по Нижнему Новгороду.

Интересы пользователя: {user_input.interests}
Доступное время: {user_input.time_hours} часов

Выбери от 3 до {max_count} мест из списка ниже, которые лучше всего соответствуют интересам пользователя и уместятся в отведенное время.
Разнообразь выбор (не только однотипные места).

Список доступных мест:
{candidates_text}

Верни JSON с массивом номеров выбранных мест (индексы от 1):
{{"selected": [1, 3, 5]}}

Только JSON, без дополнительного текста."""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "Ты — помощник для выбора туристических маршрутов. Всегда отвечай только валидным JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        selected_indices = result.get("selected", [])
        
        # Преобразуем индексы (1-based) в список достопримечательностей
        selected = []
        for idx in selected_indices[:max_count]:
            if 1 <= idx <= len(candidate_attractions):
                selected.append(candidate_attractions[idx - 1])
        
        # Если выбрано мало, добавляем еще
        if len(selected) < 3:
            for attr in candidate_attractions:
                if attr not in selected:
                    selected.append(attr)
                    if len(selected) >= 3:
                        break
        
        return selected[:max_count]
    
    def _select_simple(self, candidate_attractions: List[Attraction], 
                      max_count: int) -> List[Attraction]:
        """Простой выбор без AI (fallback)"""
        # Берем первые max_count разнообразных мест
        selected = []
        categories_used = set()
        
        for attr in candidate_attractions:
            if len(selected) >= max_count:
                break
            
            category = attr.category or "other"
            if category not in categories_used or len(categories_used) >= max_count:
                selected.append(attr)
                categories_used.add(category)
        
        # Если не набрали достаточно, добавляем любые
        while len(selected) < 3 and len(selected) < len(candidate_attractions):
            for attr in candidate_attractions:
                if attr not in selected:
                    selected.append(attr)
                    break
            else:
                break
        
        return selected[:max_count]
    
    async def generate_explanations(self,
                                   user_input: UserInput,
                                   attractions: List[Attraction]) -> Dict[str, str]:
        """Генерирует объяснения выбора"""
        if not self.use_api:
            return self._generate_simple_explanations(user_input, attractions)
        
        try:
            return await self._generate_with_ai(user_input, attractions)
        except Exception as e:
            print(f"Ошибка при генерации объяснений через AI: {e}")
            return self._generate_simple_explanations(user_input, attractions)
    
    async def _generate_with_ai(self,
                                user_input: UserInput,
                                attractions: List[Attraction]) -> Dict[str, str]:
        """Генерация объяснений через OpenAI API"""
        import openai
        
        attractions_text = "\n".join([
            f"ID: {attr.id}, Название: {attr.name}, Описание: {attr.description or 'Нет описания'}, Категория: {attr.category or 'Без категории'}"
            for attr in attractions
        ])
        
        prompt = f"""Ты — дружелюбный AI-гид по Нижнему Новгороду.

Интересы пользователя: {user_input.interests}

Для каждого из следующих мест создай короткое объяснение (1-2 предложения), почему это место подходит для пользователя с такими интересами.
Будь конкретным и дружелюбным.

Места:
{attractions_text}

Верни JSON в формате:
{{"explanations": {{"ID1": "Объяснение 1", "ID2": "Объяснение 2", ...}}}}

Только JSON, без дополнительного текста."""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "Ты — помощник для создания туристических маршрутов. Всегда отвечай только валидным JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        return result.get("explanations", {})
    
    def _generate_simple_explanations(self,
                                     user_input: UserInput,
                                     attractions: List[Attraction]) -> Dict[str, str]:
        """Простая генерация объяснений без AI"""
        explanations = {}
        
        interests_lower = user_input.interests.lower()
        
        for attr in attractions:
            explanation = f"{attr.name} — "
            
            # Пытаемся связать с интересами
            if any(word in interests_lower for word in ["арт", "искусств"]):
                if "арт" in (attr.category or "").lower() or "искусств" in (attr.category or "").lower():
                    explanation += "отличное место для любителей искусства и культуры."
                else:
                    explanation += "интересное место с культурной ценностью."
            elif any(word in interests_lower for word in ["истори", "музей"]):
                if "истори" in (attr.category or "").lower() or "музей" in (attr.category or "").lower():
                    explanation += "историческое место, отражающее богатую историю Нижнего Новгорода."
                else:
                    explanation += "место с исторической значимостью."
            elif any(word in interests_lower for word in ["кофе", "кафе"]):
                if "кафе" in (attr.category or "").lower() or "кофе" in (attr.name or "").lower():
                    explanation += "отличное место для отдыха и кофе с видом на город."
                else:
                    explanation += "интересное место для посещения."
            elif any(word in interests_lower for word in ["панорам", "вид", "красив"]):
                if "панорам" in (attr.name or "").lower() or any(tag in ["панорама", "вид"] for tag in attr.tags):
                    explanation += "прекрасный вид на город и Волгу."
                else:
                    explanation += "живописное место для прогулки."
            else:
                explanation += "отличное место, соответствующее вашим интересам."
            
            explanations[attr.id] = explanation
        
        return explanations

