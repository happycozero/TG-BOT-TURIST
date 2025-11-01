"""
Абстрактный интерфейс для работы с AI
"""

from abc import ABC, abstractmethod
from typing import List, Dict
from models.attraction import Attraction
from models.user_input import UserInput


class AIService(ABC):
    """Абстрактный класс для работы с LLM"""
    
    @abstractmethod
    async def select_attractions(self, 
                                user_input: UserInput,
                                candidate_attractions: List[Attraction],
                                max_count: int = 5) -> List[Attraction]:
        """
        Выбирает 3-5 достопримечательностей из кандидатов
        
        Args:
            user_input: Входные данные пользователя
            candidate_attractions: Кандидаты на включение в маршрут
            max_count: Максимальное количество мест
        
        Returns:
            Выбранные достопримечательности
        """
        pass
    
    @abstractmethod
    async def generate_explanations(self,
                                   user_input: UserInput,
                                   attractions: List[Attraction]) -> Dict[str, str]:
        """
        Генерирует объяснения выбора для каждого места
        
        Args:
            user_input: Входные данные пользователя
            attractions: Выбранные достопримечательности
        
        Returns:
            Словарь {attraction_id: объяснение}
        """
        pass

