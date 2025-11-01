"""
Модель маршрута
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timedelta
from models.attraction import Attraction


@dataclass
class RoutePoint:
    """Точка маршрута с временными метками"""
    
    attraction: Attraction
    arrival_time: datetime  # Время прибытия к месту
    departure_time: datetime  # Время ухода с места
    explanation: str  # Объяснение, почему выбрано это место
    travel_time_minutes: int = 0  # Время в пути от предыдущей точки
    
    def __str__(self) -> str:
        """Строковое представление для Telegram"""
        time_str = f"{self.arrival_time.strftime('%H:%M')} - {self.departure_time.strftime('%H:%M')}"
        duration = (self.departure_time - self.arrival_time).seconds // 60
        
        result = f"📍 **{self.attraction.name}**\n"
        result += f"   ⏰ Время: {time_str} ({duration} мин.)\n"
        
        if self.travel_time_minutes > 0:
            result += f"   🚶 В пути: {self.travel_time_minutes} мин.\n"
        
        result += f"   📝 Почему: {self.explanation}\n"
        
        if self.attraction.address:
            result += f"   📍 Адрес: {self.attraction.address}\n"
        
        if self.attraction.coordinates:
            lat, lon = self.attraction.coordinates
            maps_link = f"https://yandex.ru/maps/?pt={lon},{lat}&z=16"
            result += f"   🗺️ [Открыть на карте]({maps_link})\n"
        
        return result


@dataclass
class Route:
    """Персонализированный маршрут прогулки"""
    
    points: list[RoutePoint]
    start_location: str
    start_time: datetime
    total_duration_hours: float
    interests: str
    
    def __post_init__(self):
        """Валидация маршрута"""
        if len(self.points) < 3 or len(self.points) > 5:
            raise ValueError("Маршрут должен содержать от 3 до 5 точек")
    
    def format_for_telegram(self) -> str:
        """Форматирует маршрут для отправки в Telegram"""
        result = "🎯 **Ваш персональный маршрут по Нижнему Новгороду**\n\n"
        result += f"⏰ Общее время: {self.total_duration_hours:.1f} ч.\n"
        result += f"🎨 Ваши интересы: {self.interests}\n"
        result += f"🚶 Начало: {self.start_time.strftime('%H:%M')}\n\n"
        
        result += "---\n\n"
        
        for i, point in enumerate(self.points, 1):
            result += f"**Остановка {i}:**\n"
            result += str(point) + "\n\n"
        
        result += "---\n"
        result += "Приятной прогулки! 🚶‍♂️✨"
        
        return result
    
    @property
    def end_time(self) -> datetime:
        """Время окончания маршрута"""
        if not self.points:
            return self.start_time
        return self.points[-1].departure_time

