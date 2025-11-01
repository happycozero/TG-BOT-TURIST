"""
Модели данных для сервиса AI-помощник туриста
"""

from .user_input import UserInput
from .attraction import Attraction
from .route import Route, RoutePoint

__all__ = ['UserInput', 'Attraction', 'Route', 'RoutePoint']

