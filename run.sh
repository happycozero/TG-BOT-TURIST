#!/bin/bash
# Скрипт для запуска бота на Linux сервере

echo "========================================"
echo "   AI-помощник туриста - Запуск бота"
echo "========================================"
echo ""

# Проверка виртуального окружения
if [ ! -d "venv" ]; then
    echo "[ОШИБКА] Виртуальное окружение не найдено!"
    echo "Выполните: ./setup.sh"
    exit 1
fi

# Активация виртуального окружения
echo "[1/3] Активация виртуального окружения..."
source venv/bin/activate

# Проверка зависимостей
echo "[2/3] Проверка зависимостей..."
if ! python -c "import aiogram" 2>/dev/null; then
    echo "[ОШИБКА] Зависимости не установлены!"
    echo "Выполните: ./setup.sh"
    exit 1
fi

# Проверка .env файла
if [ ! -f ".env" ]; then
    echo "[ОШИБКА] Файл .env не найден!"
    echo "Создайте файл .env и укажите TELEGRAM_BOT_TOKEN"
    exit 1
fi

# Проверка наличия токена в .env
if ! grep -q "TELEGRAM_BOT_TOKEN=" .env 2>/dev/null || grep -q "TELEGRAM_BOT_TOKEN=$" .env 2>/dev/null; then
    echo "[ОШИБКА] TELEGRAM_BOT_TOKEN не указан в файле .env!"
    echo "Отредактируйте файл .env и укажите токен бота"
    exit 1
fi

# Запуск бота
echo "[3/3] Запуск бота..."
echo ""
echo "========================================"
echo ""

# Установка пути к Python для корректной работы
export PYTHONPATH="${PWD}/src:${PYTHONPATH}"

# Запуск приложения
python src/app.py

# Если бот завершился с ошибкой
EXIT_CODE=$?
if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "[ОШИБКА] Бот завершился с кодом: $EXIT_CODE"
    echo "Проверьте логи выше для диагностики проблемы"
    exit $EXIT_CODE
fi

