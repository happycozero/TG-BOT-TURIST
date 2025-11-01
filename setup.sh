#!/bin/bash
# Скрипт для первоначальной настройки проекта на Linux сервере

echo "========================================"
echo "   AI-помощник туриста - Настройка"
echo "========================================"
echo ""

# Проверка Python
echo "[1/4] Проверка Python..."
if ! command -v python3 &> /dev/null; then
    echo "[ОШИБКА] Python 3 не найден!"
    echo "Установите Python 3.10+ используя менеджер пакетов вашего дистрибутива"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "$PYTHON_VERSION"
echo ""

# Проверка версии Python (должна быть >= 3.10)
PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo "[ОШИБКА] Требуется Python 3.10 или выше!"
    echo "Текущая версия: $PYTHON_VERSION"
    exit 1
fi

# Создание виртуального окружения
echo "[2/4] Создание виртуального окружения..."
if [ -d "venv" ]; then
    echo "Виртуальное окружение уже существует. Пропускаем..."
else
    python3 -m venv venv
    if [ $? -eq 0 ]; then
        echo "Виртуальное окружение создано!"
    else
        echo "[ОШИБКА] Не удалось создать виртуальное окружение!"
        exit 1
    fi
fi
echo ""

# Активация и установка зависимостей
echo "[3/4] Активация окружения и установка зависимостей..."
source venv/bin/activate

# Обновление pip
pip install --upgrade pip --quiet

# Проверка наличия requirements.txt
if [ ! -f "requirements.txt" ]; then
    echo "[ОШИБКА] Файл requirements.txt не найден!"
    exit 1
fi

# Установка зависимостей
echo "Установка зависимостей из requirements.txt..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "Зависимости установлены успешно!"
else
    echo "[ОШИБКА] Ошибка при установке зависимостей!"
    exit 1
fi
echo ""

# Проверка .env
echo "[4/4] Проверка конфигурации..."
if [ -f ".env" ]; then
    echo "Файл .env найден."
else
    echo "[ПРЕДУПРЕЖДЕНИЕ] Файл .env не найден!"
    echo "Создайте файл .env и добавьте:"
    echo "TELEGRAM_BOT_TOKEN=ваш_токен"
    echo "OPENAI_API_KEY=ваш_ключ (опционально)"
    echo ""
    echo "Получить токен можно у @BotFather в Telegram"
fi
echo ""

# Проверка файла данных
if [ ! -f "data/attractions.json" ]; then
    if [ -f "data/attractions.example.json" ]; then
        echo "[ИНФО] Копирую пример файла данных..."
        cp data/attractions.example.json data/attractions.json
        echo "Создан data/attractions.json на основе примера"
    else
        echo "[ПРЕДУПРЕЖДЕНИЕ] Файл data/attractions.json не найден!"
    fi
fi

echo "========================================"
echo "   Настройка завершена!"
echo "========================================"
echo ""
echo "Следующие шаги:"
echo "1. Создайте файл .env с токеном бота (если еще не создан)"
echo "2. Запустите: ./run.sh"
echo "   или: source venv/bin/activate && python src/app.py"
echo ""

