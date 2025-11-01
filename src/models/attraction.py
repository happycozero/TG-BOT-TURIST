"""
Модель достопримечательности
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Attraction:
    """Объект достопримечательности в Нижнем Новгороде"""
    
    id: str  # Уникальный идентификатор
    name: str  # Название
    description: Optional[str] = None  # Описание
    category: Optional[str] = None  # Категория (музей, кофейня, панорама и т.д.)
    tags: list[str] = None  # Теги для поиска (стрит-арт, история, кофейни и т.д.)
    latitude: Optional[float] = None  # Широта
    longitude: Optional[float] = None  # Долгота
    address: Optional[str] = None  # Адрес
    visit_duration_minutes: Optional[int] = None  # Рекомендуемое время посещения в минутах
    
    def __post_init__(self):
        """Инициализация по умолчанию"""
        if self.tags is None:
            self.tags = []
    
    @property
    def coordinates(self) -> Optional[tuple[float, float]]:
        """Возвращает координаты как tuple"""
        if self.latitude is not None and self.longitude is not None:
            return (self.latitude, self.longitude)
        return None
    
    def matches_interests(self, interests_text: str) -> bool:
        """
        Проверяет, соответствует ли объект интересам пользователя
        на основе ключевых слов
        """
        interests_lower = interests_text.lower()
        
        # Проверка по категории
        if self.category and self.category.lower() in interests_lower:
            return True
        
        # Проверка по тегам
        for tag in self.tags:
            if tag.lower() in interests_lower:
                return True
        
        # Проверка по названию и описанию
        name_lower = self.name.lower()
        desc_lower = (self.description or "").lower()
        
        # Ключевые слова для поиска
        keywords = ['арт', 'истори', 'музей', 'кофе', 'панорам', 'вид', 'красив', 
                   'церков', 'храм', 'площад', 'набереж', 'парк', 'сквер']
        
        for keyword in keywords:
            if keyword in interests_lower:
                if keyword in name_lower or keyword in desc_lower:
                    return True
        
        return False

