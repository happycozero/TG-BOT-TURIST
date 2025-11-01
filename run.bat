@echo off
REM Скрипт для быстрого запуска бота на Windows

echo ========================================
echo   AI-помощник туриста - Запуск бота
echo ========================================
echo.

REM Проверка виртуального окружения
if not exist "venv\" (
    echo [ОШИБКА] Виртуальное окружение не найдено!
    echo Выполните: python -m venv venv
    pause
    exit /b 1
)

REM Активация виртуального окружения
echo [1/3] Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Проверка зависимостей
echo [2/3] Проверка зависимостей...
pip show aiogram >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Зависимости не установлены!
    echo Выполните: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Проверка .env файла
if not exist ".env" (
    echo [ПРЕДУПРЕЖДЕНИЕ] Файл .env не найден!
    echo Создайте файл .env и укажите TELEGRAM_BOT_TOKEN
    pause
    exit /b 1
)

REM Запуск бота
echo [3/3] Запуск бота...
echo.
echo ========================================
python src/app.py

pause

