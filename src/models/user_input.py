"""
Модель входных данных пользователя
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class UserInput:
    """Входные данные от пользователя"""
    
    interests: str  # Список интересов в свободной форме
    time_hours: float  # Количество часов на прогулку
    location: str  # Адрес или координаты текущего местоположения
    coordinates: Optional[tuple[float, float]] = None  # Координаты (широта, долгота) если распознаны
    
    def __post_init__(self):
        """Валидация данных"""
        if self.time_hours <= 0:
            raise ValueError("Время должно быть положительным числом")
        if not self.interests.strip():
            raise ValueError("Интересы не могут быть пустыми")
        if not self.location.strip():
            raise ValueError("Местоположение не может быть пустым")

