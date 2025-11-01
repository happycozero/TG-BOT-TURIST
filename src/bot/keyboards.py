"""
Клавиатуры для Telegram-бота
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def create_time_keyboard() -> ReplyKeyboardMarkup:
    """Создает клавиатуру для выбора времени"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="2 часа"), KeyboardButton(text="3 часа")],
            [KeyboardButton(text="4 часа"), KeyboardButton(text="6 часов")],
            [KeyboardButton(text="Другое время")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите время или введите свое"
    )
    return keyboard


def create_start_keyboard() -> ReplyKeyboardMarkup:
    """Создает стартовую клавиатуру"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="/start")]
        ],
        resize_keyboard=True
    )
    return keyboard

