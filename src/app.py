"""
Точка входа для Telegram-бота AI-помощника туриста
"""

import asyncio
import os
import sys
from pathlib import Path

# Добавляем путь к src в sys.path ДО всех импортов
# Это нужно для корректной работы относительных импортов
src_path = Path(__file__).parent.absolute()
project_root = src_path.parent.absolute()

# Добавляем src в путь для импортов
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# Добавляем корень проекта в путь
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Теперь можно импортировать
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.handlers import setup_handlers

# Загружаем переменные окружения из .env
env_path = project_root / '.env'
load_dotenv(env_path)


async def main():
    """Запуск бота"""
    # Получаем токен из переменных окружения
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    
    if not bot_token:
        print("❌ Ошибка: TELEGRAM_BOT_TOKEN не установлен!")
        print("Создайте файл .env и укажите TELEGRAM_BOT_TOKEN=your_token")
        return
    
    # Инициализация бота и диспетчера
    bot = Bot(token=bot_token, parse_mode=ParseMode.MARKDOWN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Настраиваем обработчики
    setup_handlers(dp)
    
    # Запускаем бота
    print("🤖 Бот запущен и готов к работе!")
    print("Нажмите Ctrl+C для остановки")
    
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен")

