#!/bin/bash
# Скрипт для подготовки сервера перед развертыванием бота
# Запустите на сервере: bash server_setup.sh

echo "========================================"
echo "  Подготовка сервера для Telegram бота"
echo "========================================"
echo ""

# Проверка системы
echo "[1/6] Проверка операционной системы..."
if [ -f /etc/os-release ]; then
    . /etc/os-release
    echo "Дистрибутив: $PRETTY_NAME"
    echo "Версия: $VERSION"
else
    echo "Не удалось определить дистрибутив"
fi
echo ""

# Проверка Python
echo "[2/6] Проверка Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ $PYTHON_VERSION установлен"
    
    # Проверка версии
    PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
    PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')
    
    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
        echo "⚠ Требуется Python 3.10+, текущая версия: $PYTHON_VERSION"
        echo "  Необходимо обновить Python"
    else
        echo "✓ Версия Python подходит"
    fi
else
    echo "✗ Python 3 не установлен"
    echo "  Необходимо установить Python 3.10+"
fi
echo ""

# Проверка pip
echo "[3/6] Проверка pip..."
if command -v pip3 &> /dev/null || command -v pip &> /dev/null; then
    echo "✓ pip установлен"
else
    echo "✗ pip не установлен"
    echo "  Необходимо установить pip"
fi
echo ""

# Проверка venv
echo "[4/6] Проверка venv модуля..."
if python3 -m venv --help &> /dev/null; then
    echo "✓ venv доступен"
else
    echo "✗ venv недоступен"
    echo "  Необходимо установить python3-venv"
fi
echo ""

# Проверка git
echo "[5/6] Проверка Git..."
if command -v git &> /dev/null; then
    GIT_VERSION=$(git --version)
    echo "✓ $GIT_VERSION установлен"
else
    echo "✗ Git не установлен"
    echo "  Git рекомендуется для управления кодом"
fi
echo ""

# Проверка места на диске
echo "[6/6] Проверка места на диске..."
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
echo "Использовано: ${DISK_USAGE}%"

if [ "$DISK_USAGE" -gt 90 ]; then
    echo "⚠ Мало места на диске!"
else
    echo "✓ Места достаточно"
fi
echo ""

# Рекомендации по установке
echo "========================================"
echo "  Рекомендации:"
echo "========================================"
echo ""

# Определение дистрибутива и предложение команд
if [ -f /etc/debian_version ]; then
    echo "Для установки недостающих компонентов выполните:"
    echo ""
    echo "apt update"
    echo "apt install -y python3 python3-pip python3-venv git"
    echo ""
elif [ -f /etc/redhat-release ]; then
    echo "Для установки недостающих компонентов выполните:"
    echo ""
    echo "yum install -y python3 python3-pip git"
    echo "yum groupinstall -y 'Development Tools'"
    echo ""
elif [ -f /etc/arch-release ]; then
    echo "Для установки недостающих компонентов выполните:"
    echo ""
    echo "pacman -S python python-pip git"
    echo ""
else
    echo "Установите Python 3.10+, pip и venv используя менеджер пакетов вашего дистрибутива"
fi

echo ""
echo "Следующий шаг:"
echo "1. Установите недостающие компоненты (если нужно)"
echo "2. Загрузите файлы проекта на сервер"
echo "3. Выполните ./setup.sh в директории проекта"
echo ""

