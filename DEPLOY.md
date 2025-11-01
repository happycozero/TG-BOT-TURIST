# Инструкция по развертыванию Telegram бота на сервере

## Информация о сервере

- **IPv6 адрес:** `2a03:6f01:1:2::1:5ab1`
- **Подключение по SSH:** `ssh root@2a03:6f01:1:2::1:5ab1`

## Диагностика подключения

### Проверка IPv6 на вашем компьютере

**Windows PowerShell:**
```powershell
# Проверка поддержки IPv6
ipconfig | Select-String "IPv6"

# Проверка пинга локального IPv6
ping -6 ::1

# Проверка пинга внешнего IPv6 (например, Google)
ping -6 ipv6.google.com
```

**Если IPv6 не работает:**
1. Возможно, ваш интернет-провайдер не поддерживает IPv6
2. Возможно, IPv6 отключен в настройках Windows
3. Возможно, нужно получить IPv4 адрес сервера у хостинг-провайдера

### Альтернативные способы подключения

1. **Использование IPv4 адреса** (если доступен)
   ```bash
   ssh root@<IPv4_адрес>
   ```

2. **Через хостинг-панель** (если доступна)
   - Используйте веб-интерфейс хостинга для доступа к серверу

3. **Использование SSH клиента с явным указанием IPv6**
   ```bash
   ssh -6 root@2a03:6f01:1:2::1:5ab1
   ```

4. **Проверка доступности через онлайн-сервисы**
   - Используйте онлайн SSH клиенты, если локальное подключение не работает

## Быстрый старт

### 1. Подключение к серверу

**Если IPv6 работает:**
```bash
ssh root@2a03:6f01:1:2::1:5ab1
```

**Если IPv6 не работает, используйте IPv4:**
```bash
ssh root@<IPv4_адрес_сервера>
```

**Принудительное использование IPv6:**
```bash
ssh -6 root@2a03:6f01:1:2::1:5ab1
```

### 2. Установка зависимостей на сервере

**Проверьте, что установлено на сервере:**
```bash
# Проверка Python
python3 --version

# Проверка pip
pip3 --version

# Проверка git
git --version
```

**Если чего-то не хватает, установите зависимости:**

Для **Ubuntu/Debian**:
```bash
# Обновление системы
apt update && apt upgrade -y

# Установка необходимых пакетов
apt install -y python3 python3-pip python3-venv git curl
```

Для **CentOS/RHEL**:
```bash
yum update -y
yum install -y python3 python3-pip git curl
```

Для **других дистрибутивов** - используйте соответствующий менеджер пакетов.

**Или используйте скрипт проверки:**
```bash
# Загрузите server_setup.sh на сервер и выполните
bash server_setup.sh
```

### 3. Клонирование проекта (если есть репозиторий) или загрузка файлов

**Вариант A: Если проект в Git**
```bash
cd /opt
git clone <ваш_репозиторий> telegram-bot
cd telegram-bot
```

**Вариант B: Загрузка файлов вручную**
```bash
# Создайте директорию проекта
mkdir -p /opt/telegram-bot
cd /opt/telegram-bot

# Загрузите файлы проекта (через scp, sftp или другой способ)
# Например, с локальной машины:
# scp -r . root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

### 4. Настройка проекта

```bash
cd /opt/telegram-bot

# Запустите скрипт установки
chmod +x setup.sh
./setup.sh
```

### 5. Создание файла .env

```bash
nano .env
```

Добавьте в файл:
```env
TELEGRAM_BOT_TOKEN=ваш_токен_бота
OPENAI_API_KEY=ваш_ключ_openai
```

Чтобы получить токен бота:
1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям
4. Скопируйте полученный токен

### 6. Подготовка данных (если нужно)

Убедитесь, что файл `data/attractions.json` существует:
```bash
# Если есть только пример
cp data/attractions.example.json data/attractions.json

# Отредактируйте при необходимости
nano data/attractions.json
```

### 7. Тестовый запуск

```bash
chmod +x run.sh
./run.sh
```

Проверьте, что бот отвечает в Telegram. Если всё работает, остановите бота (Ctrl+C).

### 8. Настройка автозапуска через systemd

```bash
# Скопируйте service файл
cp telegram-bot.service /etc/systemd/system/

# Отредактируйте пути при необходимости
nano /etc/systemd/system/telegram-bot.service

# Перезагрузите systemd
systemctl daemon-reload

# Включите автозапуск
systemctl enable telegram-bot

# Запустите службу
systemctl start telegram-bot

# Проверьте статус
systemctl status telegram-bot
```

### 9. Просмотр логов

```bash
# Просмотр логов в реальном времени
journalctl -u telegram-bot -f

# Последние 100 строк
journalctl -u telegram-bot -n 100
```

## Управление ботом

```bash
# Запуск
systemctl start telegram-bot

# Остановка
systemctl stop telegram-bot

# Перезапуск
systemctl restart telegram-bot

# Статус
systemctl status telegram-bot

# Отключение автозапуска
systemctl disable telegram-bot
```

## Обновление бота

```bash
cd /opt/telegram-bot

# Если используете Git
git pull

# Обновите зависимости
./setup.sh

# Перезапустите бота
systemctl restart telegram-bot
```

## Безопасность

1. **Не храните .env в репозитории** - он уже в .gitignore
2. **Ограничьте доступ к директории проекта:**
   ```bash
   chmod 700 /opt/telegram-bot
   chmod 600 /opt/telegram-bot/.env
   ```

3. **Используйте отдельного пользователя (рекомендуется):**
   ```bash
   # Создать пользователя
   useradd -m -s /bin/bash telegram-bot
   
   # Переместить проект
   mv /opt/telegram-bot /home/telegram-bot/
   chown -R telegram-bot:telegram-bot /home/telegram-bot/telegram-bot
   
   # В telegram-bot.service изменить User=root на User=telegram-bot
   ```

## Устранение проблем

### Бот не запускается

```bash
# Проверьте логи
journalctl -u telegram-bot -n 50

# Проверьте .env файл
cat /opt/telegram-bot/.env

# Проверьте Python и зависимости
cd /opt/telegram-bot
source venv/bin/activate
python src/app.py
```

### Проверка подключения к Telegram API

```bash
# Проверьте доступность API
curl -I https://api.telegram.org

# Проверьте токен (замените YOUR_TOKEN)
curl https://api.telegram.org/botYOUR_TOKEN/getMe
```

## Резервное копирование

Рекомендуется регулярно делать резервные копии:
- `.env` файл с токенами
- `data/attractions.json` с данными
- Весь проект (опционально)

```bash
# Пример создания бэкапа
tar -czf telegram-bot-backup-$(date +%Y%m%d).tar.gz \
  /opt/telegram-bot/.env \
  /opt/telegram-bot/data/
```

