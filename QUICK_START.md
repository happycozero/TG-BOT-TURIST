# Быстрый старт - Развертывание на сервере

## Шаг 1: Подключение к серверу

**Если IPv6 работает:**
```bash
ssh root@2a03:6f01:1:2::1:5ab1
```

**Если IPv6 не работает, проверьте:**
1. Есть ли у сервера IPv4 адрес (уточните у хостинг-провайдера)
2. Используйте `ssh root@<IPv4_адрес>` вместо IPv6

**Принудительное использование IPv6:**
```bash
ssh -6 root@2a03:6f01:1:2::1:5ab1
```

**Если не получается подключиться**, см. файл `TROUBLESHOOTING.md` для диагностики проблем с IPv6.

## Шаг 2: Подготовка сервера

```bash
# Установка Python и зависимостей (Ubuntu/Debian)
apt update && apt install -y python3 python3-pip python3-venv git

# Создайте директорию для проекта
mkdir -p /opt/telegram-bot
cd /opt/telegram-bot
```

## Шаг 3: Загрузка файлов проекта

Загрузите все файлы проекта на сервер (через `scp`, `git clone` или `sftp`).

Например, с локальной машины:
```bash
scp -r . root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

## Шаг 4: Установка и настройка

```bash
cd /opt/telegram-bot

# Сделайте скрипты исполняемыми
chmod +x setup.sh run.sh

# Запустите установку
./setup.sh
```

## Шаг 5: Создание .env файла

```bash
nano .env
```

Добавьте:
```
TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
OPENAI_API_KEY=ваш_ключ_openai
```

## Шаг 6: Подготовка данных

```bash
# Если файл данных не существует, скопируйте пример
if [ ! -f "data/attractions.json" ]; then
    cp data/attractions.example.json data/attractions.json
fi
```

## Шаг 7: Тестовый запуск

```bash
./run.sh
```

Если бот работает, нажмите `Ctrl+C` для остановки.

## Шаг 8: Настройка автозапуска

```bash
# Установите service файл
cp telegram-bot.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable telegram-bot
systemctl start telegram-bot

# Проверьте статус
systemctl status telegram-bot
```

Готово! Бот запущен и будет автоматически запускаться при перезагрузке сервера.

## Полезные команды

```bash
# Просмотр логов
journalctl -u telegram-bot -f

# Перезапуск бота
systemctl restart telegram-bot

# Остановка
systemctl stop telegram-bot
```

