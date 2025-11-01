"""
Сопоставление интересов пользователя с достопримечательностями
"""

from typing import List
from models.attraction import Attraction
from models.user_input import UserInput


class InterestMatcher:
    """Сопоставляет интересы пользователя с достопримечательностями"""
    
    def __init__(self, attractions: List[Attraction]):
        """
        Инициализация
        
        Args:
            attractions: Список всех доступных достопримечательностей
        """
        self.attractions = attractions
    
    def match(self, user_input: UserInput, max_results: int = 15) -> List[Attraction]:
        """
        Находит достопримечательности, соответствующие интересам пользователя
        
        Args:
            user_input: Входные данные пользователя
            max_results: Максимальное количество результатов
        
        Returns:
            Список подходящих достопримечательностей
        """
        matched = []
        
        for attraction in self.attractions:
            if attraction.matches_interests(user_input.interests):
                matched.append(attraction)
        
        # Если совпадений мало, добавляем популярные места
        if len(matched) < 5:
            popular = [a for a in self.attractions if a.id in ["1", "2", "5"]]
            for attr in popular:
                if attr not in matched:
                    matched.append(attr)
        
        # Ограничиваем количество
        return matched[:max_results]
    
    def get_by_category(self, category: str) -> List[Attraction]:
        """Получает достопримечательности по категории"""
        return [a for a in self.attractions if a.category == category]
    
    def get_by_tags(self, tags: List[str]) -> List[Attraction]:
        """Получает достопримечательности по тегам"""
        matched = []
        for attraction in self.attractions:
            if any(tag.lower() in [t.lower() for t in attraction.tags] for tag in tags):
                matched.append(attraction)
        return matched

