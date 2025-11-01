"""
Загрузчик данных о достопримечательностях
"""

import json
import csv
import os
from pathlib import Path
from typing import List, Optional
from models.attraction import Attraction


class DataLoader:
    """Загружает и парсит данные о достопримечательностях"""
    
    def __init__(self, data_path: Optional[str] = None):
        """
        Инициализация загрузчика
        
        Args:
            data_path: Путь к файлу с данными (CSV или JSON)
        """
        if data_path is None:
            # Путь по умолчанию
            project_root = Path(__file__).parent.parent.parent
            data_path = project_root / "data" / "attractions.json"
        
        self.data_path = Path(data_path)
        self._attractions: List[Attraction] = []
    
    def load_from_json(self, file_path: Optional[str] = None) -> List[Attraction]:
        """Загружает данные из JSON файла"""
        if file_path:
            path = Path(file_path)
        else:
            path = self.data_path
        
        if not path.exists():
            # Если файла нет, возвращаем примерные данные
            return self._get_sample_data()
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        attractions = []
        for item in data:
            attraction = Attraction(
                id=str(item.get('id', len(attractions))),
                name=item.get('name', 'Неизвестное место'),
                description=item.get('description'),
                category=item.get('category'),
                tags=item.get('tags', []),
                latitude=item.get('latitude'),
                longitude=item.get('longitude'),
                address=item.get('address'),
                visit_duration_minutes=item.get('visit_duration_minutes', 60)
            )
            attractions.append(attraction)
        
        self._attractions = attractions
        return attractions
    
    def load_from_csv(self, file_path: Optional[str] = None) -> List[Attraction]:
        """Загружает данные из CSV файла"""
        if file_path:
            path = Path(file_path)
        else:
            path = self.data_path.with_suffix('.csv')
        
        if not path.exists():
            return self._get_sample_data()
        
        attractions = []
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                attraction = Attraction(
                    id=str(row.get('id', len(attractions))),
                    name=row.get('name', 'Неизвестное место'),
                    description=row.get('description'),
                    category=row.get('category'),
                    tags=row.get('tags', '').split(',') if row.get('tags') else [],
                    latitude=float(row['latitude']) if row.get('latitude') else None,
                    longitude=float(row['longitude']) if row.get('longitude') else None,
                    address=row.get('address'),
                    visit_duration_minutes=int(row['visit_duration_minutes']) if row.get('visit_duration_minutes') else 60
                )
                attractions.append(attraction)
        
        self._attractions = attractions
        return attractions
    
    def load(self) -> List[Attraction]:
        """Автоматически определяет формат и загружает данные"""
        if self.data_path.suffix == '.json':
            return self.load_from_json()
        elif self.data_path.suffix == '.csv':
            return self.load_from_csv()
        else:
            # Пробуем оба формата
            if self.data_path.with_suffix('.json').exists():
                return self.load_from_json(self.data_path.with_suffix('.json'))
            elif self.data_path.with_suffix('.csv').exists():
                return self.load_from_csv(self.data_path.with_suffix('.csv'))
            else:
                return self._get_sample_data()
    
    def _get_sample_data(self) -> List[Attraction]:
        """
        Возвращает примерные данные для тестирования
        (на основе реальных мест Нижнего Новгорода)
        """
        return [
            Attraction(
                id="1",
                name="Нижегородский Кремль",
                description="Древняя крепость, символ Нижнего Новгорода",
                category="История",
                tags=["история", "архитектура", "панорама"],
                latitude=56.3287,
                longitude=44.0075,
                address="Кремль, 6А, Нижний Новгород",
                visit_duration_minutes=90
            ),
            Attraction(
                id="2",
                name="Чкаловская лестница",
                description="Самая длинная лестница в России, соединяет Верхне-Волжскую набережную с Нижне-Волжской",
                category="Архитектура",
                tags=["панорама", "вид", "архитектура"],
                latitude=56.3287,
                longitude=44.0056,
                address="Нижний Новгород, Чкаловская лестница",
                visit_duration_minutes=45
            ),
            Attraction(
                id="3",
                name="Кафедральный собор Александра Невского",
                description="Православный храм на Стрелке, место слияния Оки и Волги",
                category="Религия",
                tags=["религия", "архитектура", "история"],
                latitude=56.3333,
                longitude=44.0139,
                address="ул. Стрелка, Нижний Новгород",
                visit_duration_minutes=60
            ),
            Attraction(
                id="4",
                name="Площадь Минина и Пожарского",
                description="Главная площадь города с памятником Минину и Пожарскому",
                category="История",
                tags=["история", "площадь", "памятник"],
                latitude=56.3264,
                longitude=44.0078,
                address="пл. Минина и Пожарского, Нижний Новгород",
                visit_duration_minutes=30
            ),
            Attraction(
                id="5",
                name="Улица Большая Покровская",
                description="Пешеходная улица с исторической застройкой, кафе и сувенирными лавками",
                category="Архитектура",
                tags=["кофейни", "кафе", "история", "архитектура", "прогулки"],
                latitude=56.3206,
                longitude=44.0025,
                address="ул. Большая Покровская, Нижний Новгород",
                visit_duration_minutes=120
            ),
            Attraction(
                id="6",
                name="Верхне-Волжская набережная",
                description="Живописная набережная с видом на Волгу",
                category="Прогулки",
                tags=["панорама", "вид", "прогулки", "природа"],
                latitude=56.3292,
                longitude=44.0061,
                address="Верхне-Волжская набережная, Нижний Новгород",
                visit_duration_minutes=90
            ),
            Attraction(
                id="7",
                name="Музей истории художественных промыслов",
                description="Музей народных промыслов Нижегородской области",
                category="Музей",
                tags=["музей", "история", "культура"],
                latitude=56.3200,
                longitude=44.0000,
                address="ул. Большая Покровская, 43, Нижний Новгород",
                visit_duration_minutes=60
            ),
            Attraction(
                id="8",
                name="Центр современного искусства 'Арсенал'",
                description="Галерея современного искусства в здании бывшего Арсенала",
                category="Искусство",
                tags=["искусство", "музей", "современное искусство", "выставки"],
                latitude=56.3300,
                longitude=44.0100,
                address="Кремль, 6, Нижний Новгород",
                visit_duration_minutes=75
            ),
            Attraction(
                id="9",
                name="Парк 'Швейцария'",
                description="Парк с красивыми видами и прогулочными тропами",
                category="Природа",
                tags=["парк", "природа", "прогулки", "панорама"],
                latitude=56.3189,
                longitude=44.0150,
                address="пр. Гагарина, парк Швейцария",
                visit_duration_minutes=90
            ),
            Attraction(
                id="10",
                name="Кафе 'Небо'",
                description="Кафе на крыше с панорамным видом на город",
                category="Кафе",
                tags=["кофейни", "кафе", "панорама", "вид"],
                latitude=56.3278,
                longitude=44.0089,
                address="ул. Большая Покровская, 2",
                visit_duration_minutes=45
            ),
        ]
    
    def get_all(self) -> List[Attraction]:
        """Возвращает все загруженные достопримечательности"""
        if not self._attractions:
            self.load()
        return self._attractions

