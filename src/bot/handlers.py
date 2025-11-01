"""
Обработчики сообщений для Telegram-бота
"""

import re
import asyncio
from datetime import datetime
from typing import Optional

from aiogram import Router, F
from aiogram.types import Message, Location
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext

from models.user_input import UserInput
from models.route import Route
from services.data_loader import DataLoader
from services.interest_matcher import InterestMatcher
from services.time_allocator import TimeAllocator
from services.route_builder import RouteBuilder
from ai.openai_service import OpenAIService
from bot.states import ConversationStates
from bot.keyboards import create_time_keyboard

router = Router()

# Глобальные сервисы (в реальном приложении лучше использовать DI)
data_loader = DataLoader()
attractions = data_loader.load()
interest_matcher = InterestMatcher(attractions)
time_allocator = TimeAllocator()
route_builder = RouteBuilder(interest_matcher, time_allocator)
ai_service = OpenAIService()


def extract_coordinates(text: str) -> Optional[tuple[float, float]]:
    """Извлекает координаты из текста"""
    # Паттерны для координат
    patterns = [
        r'(-?\d+\.?\d*)[,\s]+(-?\d+\.?\d*)',  # 56.3269, 44.0075
        r'(\d+)°\s*(\d+)[\'′]\s*(\d+)[″"]?\s*[NS]',  # Градусы (упрощенно)
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            try:
                lat = float(match.group(1))
                lon = float(match.group(2))
                # Проверяем диапазоны для Нижнего Новгорода
                if 56.0 <= lat <= 56.5 and 43.5 <= lon <= 44.5:
                    return (lat, lon)
            except:
                pass
    
    return None


def extract_time_hours(text: str) -> Optional[float]:
    """Извлекает количество часов из текста"""
    # Пробуем найти число
    numbers = re.findall(r'\d+\.?\d*', text)
    if numbers:
        hours = float(numbers[0])
        if 0.5 <= hours <= 12:
            return hours
    
    # Специальные случаи
    text_lower = text.lower()
    if "полтора" in text_lower or "1.5" in text:
        return 1.5
    if "два" in text_lower and "часа" in text_lower:
        return 2.0
    if "три" in text_lower and "часа" in text_lower:
        return 3.0
    if "четыре" in text_lower and "часа" in text_lower:
        return 4.0
    
    return None


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """Обработчик команды /start"""
    await state.clear()
    
    welcome_text = (
        "👋 Привет! Я AI-помощник туриста по Нижнему Новгороду.\n\n"
        "Я помогу составить персональный маршрут прогулки на основе твоих интересов!\n\n"
        "Давай начнем. Расскажи, что тебе интересно?\n"
        "(Например: стрит-арт, история, кофейни, панорамы, музеи, архитектура)"
    )
    
    await message.answer(welcome_text)
    await state.set_state(ConversationStates.waiting_interests)


@router.message(StateFilter(ConversationStates.waiting_interests))
async def process_interests(message: Message, state: FSMContext):
    """Обработка интересов пользователя"""
    interests = message.text.strip()
    
    if len(interests) < 3:
        await message.answer("Пожалуйста, опиши свои интересы подробнее (минимум 3 символа).")
        return
    
    await state.update_data(interests=interests)
    
    next_text = (
        f"Отлично! Я учту твои интересы: {interests}\n\n"
        "Сколько у тебя свободного времени на прогулку?\n"
        "(Выбери время или напиши своё в часах)"
    )
    
    await message.answer(next_text, reply_markup=create_time_keyboard())
    await state.set_state(ConversationStates.waiting_time)


@router.message(StateFilter(ConversationStates.waiting_time))
async def process_time(message: Message, state: FSMContext):
    """Обработка времени"""
    time_text = message.text.strip()
    time_hours = extract_time_hours(time_text)
    
    if time_hours is None:
        await message.answer(
            "Пожалуйста, укажи время числом в часах (например: 2, 3, 4 или 1.5).\n"
            "Или выбери один из вариантов на клавиатуре."
        )
        return
    
    await state.update_data(time_hours=time_hours)
    
    next_text = (
        f"Понятно! У тебя есть {time_hours} часов.\n\n"
        "Теперь укажи, где ты сейчас находишься?\n"
        "(Можешь отправить адрес, координаты или геолокацию)"
    )
    
    await message.answer(next_text)
    await state.set_state(ConversationStates.waiting_location)


@router.message(StateFilter(ConversationStates.waiting_location), F.location)
async def process_location_geo(message: Message, state: FSMContext):
    """Обработка геолокации"""
    location: Location = message.location
    coords = (location.latitude, location.longitude)
    location_text = f"Координаты: {location.latitude}, {location.longitude}"
    
    await state.update_data(
        location=location_text,
        coordinates=coords
    )
    
    await process_route_request(message, state)


@router.message(StateFilter(ConversationStates.waiting_location))
async def process_location_text(message: Message, state: FSMContext):
    """Обработка текстового местоположения"""
    location_text = message.text.strip()
    coords = extract_coordinates(location_text)
    
    if not coords:
        # Если координаты не найдены, используем текст как адрес
        coords = None
    
    await state.update_data(
        location=location_text,
        coordinates=coords
    )
    
    await process_route_request(message, state)


async def process_route_request(message: Message, state: FSMContext):
    """Обработка запроса на построение маршрута"""
    await state.set_state(ConversationStates.processing)
    
    # Показываем, что обрабатываем
    processing_msg = await message.answer("🔄 Создаю персональный маршрут... Это займет несколько секунд.")
    
    try:
        # Получаем данные из состояния
        data = await state.get_data()
        user_input = UserInput(
            interests=data["interests"],
            time_hours=data["time_hours"],
            location=data["location"],
            coordinates=data.get("coordinates")
        )
        
        # Шаг 1: Находим подходящие места
        candidate_attractions = interest_matcher.match(user_input, max_results=15)
        
        if not candidate_attractions:
            await processing_msg.edit_text(
                "❌ К сожалению, не удалось найти места по твоим интересам.\n"
                "Попробуй указать другие интересы."
            )
            await state.clear()
            return
        
        # Шаг 2: AI выбирает финальные места
        selected_attractions = await ai_service.select_attractions(
            user_input,
            candidate_attractions,
            max_count=5
        )
        
        if len(selected_attractions) < 3:
            # Если выбрано мало, добавляем еще
            for attr in candidate_attractions:
                if attr not in selected_attractions:
                    selected_attractions.append(attr)
                    if len(selected_attractions) >= 3:
                        break
        
        # Шаг 3: Генерируем объяснения
        explanations = await ai_service.generate_explanations(
            user_input,
            selected_attractions
        )
        
        # Шаг 4: Строим маршрут
        route = route_builder.build_route(
            user_input,
            selected_attractions,
            explanations
        )
        
        # Шаг 5: Отправляем результат
        route_text = route.format_for_telegram()
        
        # Разбиваем на части, если слишком длинное (лимит Telegram ~4096 символов)
        if len(route_text) > 4000:
            parts = route_text.split("\n\n")
            current_part = ""
            for part in parts:
                if len(current_part + part) > 4000:
                    await message.answer(current_part, parse_mode="Markdown")
                    current_part = part + "\n\n"
                else:
                    current_part += part + "\n\n"
            if current_part:
                await message.answer(current_part, parse_mode="Markdown")
        else:
            await processing_msg.edit_text(route_text, parse_mode="Markdown")
        
        # Предлагаем создать новый маршрут
        await message.answer(
            "Хочешь создать еще один маршрут? Напиши /start"
        )
        
    except Exception as e:
        error_text = f"❌ Произошла ошибка при создании маршрута: {str(e)}\n\nПопробуй еще раз, написав /start"
        await processing_msg.edit_text(error_text)
        print(f"Ошибка: {e}")  # Логирование для отладки
    
    finally:
        await state.clear()


def setup_handlers(dp):
    """Настраивает обработчики для диспетчера"""
    dp.include_router(router)

