"""
Распределение времени для маршрута
"""

import math
from typing import List
from models.attraction import Attraction


class TimeAllocator:
    """Распределяет время между точками маршрута"""
    
    # Пешеходная скорость (км/ч)
    WALKING_SPEED_KMH = 5.0
    
    # Скорость в метрах в минуту
    WALKING_SPEED_MPM = (WALKING_SPEED_KMH * 1000) / 60
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Вычисляет расстояние между двумя точками по формуле гаверсинуса
        (в метрах)
        """
        # Радиус Земли в метрах
        R = 6371000
        
        # Преобразование в радианы
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        
        # Формула гаверсинуса
        a = (math.sin(delta_phi / 2) ** 2 +
             math.cos(phi1) * math.cos(phi2) *
             math.sin(delta_lambda / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def calculate_travel_time(self, attr1: Attraction, attr2: Attraction) -> int:
        """
        Вычисляет время в пути между двумя достопримечательностями
        
        Args:
            attr1: Первая достопримечательность
            attr2: Вторая достопримечательность
        
        Returns:
            Время в минутах
        """
        if not attr1.coordinates or not attr2.coordinates:
            # Если нет координат, оцениваем по умолчанию
            return 15
        
        lat1, lon1 = attr1.coordinates
        lat2, lon2 = attr2.coordinates
        
        distance_meters = self.haversine_distance(lat1, lon1, lat2, lon2)
        
        # Время в минутах
        time_minutes = distance_meters / self.WALKING_SPEED_MPM
        
        # Добавляем 10% на ожидания, светофоры и т.д.
        time_minutes *= 1.1
        
        return int(time_minutes)
    
    def calculate_optimal_order(self, attractions: List[Attraction], 
                               start_coords: tuple[float, float]) -> List[Attraction]:
        """
        Находит оптимальный порядок посещения (ближайшие первыми)
        
        Args:
            attractions: Список достопримечательностей
            start_coords: Координаты стартовой точки (lat, lon)
        
        Returns:
            Отсортированный список достопримечательностей
        """
        if not attractions:
            return []
        
        # Вычисляем расстояния от стартовой точки
        distances = []
        start_lat, start_lon = start_coords
        
        for attr in attractions:
            if attr.coordinates:
                dist = self.haversine_distance(
                    start_lat, start_lon,
                    attr.coordinates[0], attr.coordinates[1]
                )
            else:
                dist = float('inf')
            distances.append((dist, attr))
        
        # Сортируем по расстоянию
        distances.sort(key=lambda x: x[0])
        
        # Оптимизируем порядок (жадный алгоритм ближайшего соседа)
        ordered = []
        remaining = [attr for _, attr in distances]
        current_coords = start_coords
        
        while remaining:
            best_attr = None
            best_dist = float('inf')
            best_idx = -1
            
            for idx, attr in enumerate(remaining):
                if attr.coordinates:
                    dist = self.haversine_distance(
                        current_coords[0], current_coords[1],
                        attr.coordinates[0], attr.coordinates[1]
                    )
                    if dist < best_dist:
                        best_dist = dist
                        best_attr = attr
                        best_idx = idx
            
            if best_attr:
                ordered.append(best_attr)
                remaining.pop(best_idx)
                current_coords = best_attr.coordinates or current_coords
            else:
                # Если нет координат, просто добавляем первое
                ordered.append(remaining.pop(0))
        
        return ordered
    
    def estimate_total_time(self, attractions: List[Attraction],
                           start_coords: tuple[float, float]) -> int:
        """
        Оценивает общее время маршрута (включая перемещения)
        
        Args:
            attractions: Список достопримечательностей
            start_coords: Координаты стартовой точки
        
        Returns:
            Общее время в минутах
        """
        if not attractions:
            return 0
        
        ordered = self.calculate_optimal_order(attractions, start_coords)
        
        total_time = 0
        current_coords = start_coords
        
        for attr in ordered:
            # Время в пути
            if attr.coordinates:
                travel_time = self.calculate_travel_time(
                    Attraction(id="", name="", latitude=current_coords[0], 
                             longitude=current_coords[1]),
                    attr
                )
            else:
                travel_time = 15  # По умолчанию
            
            total_time += travel_time
            
            # Время на осмотр
            visit_time = attr.visit_duration_minutes or 60
            total_time += visit_time
            
            # Обновляем текущие координаты
            if attr.coordinates:
                current_coords = attr.coordinates
        
        return total_time

