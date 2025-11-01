"""
Построитель маршрутов
"""

from typing import List
from datetime import datetime, timedelta
from models.user_input import UserInput
from models.attraction import Attraction
from models.route import Route, RoutePoint
from services.interest_matcher import InterestMatcher
from services.time_allocator import TimeAllocator


class RouteBuilder:
    """Строит персонализированные маршруты"""
    
    def __init__(self, interest_matcher: InterestMatcher, 
                 time_allocator: TimeAllocator):
        """
        Инициализация
        
        Args:
            interest_matcher: Сопоставитель интересов
            time_allocator: Распределитель времени
        """
        self.interest_matcher = interest_matcher
        self.time_allocator = time_allocator
    
    def build_route(self, user_input: UserInput, 
                   selected_attractions: List[Attraction],
                   explanations: dict[str, str],
                   start_time: datetime = None) -> Route:
        """
        Строит маршрут из выбранных достопримечательностей
        
        Args:
            user_input: Входные данные пользователя
            selected_attractions: Выбранные достопримечательности (3-5 шт)
            explanations: Словарь {attraction_id: объяснение}
            start_time: Время начала (если None, используется текущее)
        
        Returns:
            Готовый маршрут
        """
        if start_time is None:
            start_time = datetime.now()
        
        # Получаем стартовые координаты
        start_coords = user_input.coordinates
        if not start_coords:
            # Если координаты не распознаны, используем центр города
            start_coords = (56.3269, 44.0075)  # Центр Нижнего Новгорода
        
        # Оптимизируем порядок посещения
        ordered_attractions = self.time_allocator.calculate_optimal_order(
            selected_attractions, start_coords
        )
        
        # Строим точки маршрута
        points = []
        current_time = start_time
        current_coords = start_coords
        
        for i, attr in enumerate(ordered_attractions):
            # Время в пути от предыдущей точки
            travel_time = 0
            if i > 0 or current_coords != start_coords:
                prev_attr = Attraction(
                    id="start",
                    name="Старт",
                    latitude=current_coords[0],
                    longitude=current_coords[1]
                )
                travel_time = self.time_allocator.calculate_travel_time(prev_attr, attr)
            
            arrival_time = current_time + timedelta(minutes=travel_time)
            
            # Время на осмотр
            visit_duration = attr.visit_duration_minutes or 60
            departure_time = arrival_time + timedelta(minutes=visit_duration)
            
            # Получаем объяснение
            explanation = explanations.get(attr.id, 
                f"Интересное место в Нижнем Новгороде, соответствующее вашим интересам.")
            
            point = RoutePoint(
                attraction=attr,
                arrival_time=arrival_time,
                departure_time=departure_time,
                explanation=explanation,
                travel_time_minutes=travel_time
            )
            
            points.append(point)
            current_time = departure_time
            if attr.coordinates:
                current_coords = attr.coordinates
        
        # Создаем маршрут
        route = Route(
            points=points,
            start_location=user_input.location,
            start_time=start_time,
            total_duration_hours=user_input.time_hours,
            interests=user_input.interests
        )
        
        return route

