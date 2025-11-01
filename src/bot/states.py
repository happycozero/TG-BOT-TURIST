"""
Состояния диалога пользователя
"""

from aiogram.fsm.state import State, StatesGroup


class ConversationStates(StatesGroup):
    """Состояния диалога с пользователем"""
    
    waiting_interests = State()  # Ожидание интересов
    waiting_time = State()  # Ожидание времени
    waiting_location = State()  # Ожидание местоположения
    processing = State()  # Обработка запроса

