@echo off
REM Скрипт для первоначальной настройки проекта на Windows

echo ========================================
echo   AI-помощник туриста - Настройка
echo ========================================
echo.

REM Проверка Python
echo [1/4] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден!
    echo Установите Python 3.10+ с python.org
    pause
    exit /b 1
)
python --version
echo.

REM Создание виртуального окружения
echo [2/4] Создание виртуального окружения...
if exist "venv\" (
    echo Виртуальное окружение уже существует. Пропускаем...
) else (
    python -m venv venv
    echo Виртуальное окружение создано!
)
echo.

REM Активация и установка зависимостей
echo [3/4] Активация окружения и установка зависимостей...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
echo.

REM Проверка .env
echo [4/4] Проверка конфигурации...
if exist ".env" (
    echo Файл .env найден.
) else (
    echo [ПРЕДУПРЕЖДЕНИЕ] Файл .env не найден!
    echo Создайте файл .env и добавьте:
    echo TELEGRAM_BOT_TOKEN=ваш_токен
    echo.
    echo Получить токен можно у @BotFather в Telegram
)
echo.

echo ========================================
echo   Настройка завершена!
echo ========================================
echo.
echo Следующие шаги:
echo 1. Создайте файл .env с токеном бота
echo 2. Запустите: run.bat
echo    или: python src/app.py
echo.

pause

