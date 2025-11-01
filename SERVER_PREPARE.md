# Подготовка сервера к развертыванию

## Шаг 1: Проверка текущего состояния

Вы уже подключены к серверу. Проверьте, что установлено:

```bash
# Проверка Python
python3 --version

# Проверка pip
pip3 --version || pip --version

# Проверка git
git --version

# Проверка системы
cat /etc/os-release
```

## Шаг 2: Установка необходимых компонентов

### Для Ubuntu/Debian серверов:

```bash
# Обновление списка пакетов
apt update

# Установка необходимых компонентов
apt install -y python3 python3-pip python3-venv git curl wget

# Проверка установки
python3 --version
pip3 --version
```

### Для CentOS/RHEL серверов:

```bash
yum update -y
yum install -y python3 python3-pip git curl wget

# Проверка установки
python3 --version
pip3 --version
```

## Шаг 3: Создание директории для проекта

```bash
# Создайте директорию для бота
mkdir -p /opt/telegram-bot
cd /opt/telegram-bot

# Проверьте текущую директорию
pwd
```

## Шаг 4: Подготовка к загрузке файлов

Убедитесь, что у вас есть доступ для записи:
```bash
# Проверка прав
ls -la /opt

# Если нужно, дайте права
chmod 755 /opt
```

## Шаг 5: Загрузка файлов проекта

**Вариант A: Через SCP с вашего компьютера**

На вашем локальном компьютере (в PowerShell или Git Bash):
```bash
# Перейдите в директорию проекта
cd C:\Users\user\OneDrive\Документы\_prodevlab

# Загрузите файлы на сервер (для IPv6 используйте квадратные скобки!)
scp -r * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/

# Или с явным указанием IPv6
scp -6 -r * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

**Если SCP не работает** (проблемы с IPv6), см. файл `UPLOAD_FILES.md` для альтернативных способов.

**Вариант B: Через SFTP**

Используйте клиент типа WinSCP или FileZilla:
- Хост: `2a03:6f01:1:2::1:5ab1`
- Пользователь: `root`
- Порт: `22`
- Протокол: SFTP

**Вариант C: Через Git (если проект в репозитории)**

```bash
cd /opt
git clone <URL_вашего_репозитория> telegram-bot
cd telegram-bot
```

**Вариант D: Создать файлы вручную на сервере**

Если загрузка затруднена, можно создать основные файлы напрямую на сервере через `nano` или `vim`.

## Шаг 6: Проверка загруженных файлов

```bash
cd /opt/telegram-bot
ls -la

# Должны быть видны файлы:
# - setup.sh
# - run.sh
# - requirements.txt
# - src/
# - data/
```

## Шаг 7: Запуск установки

```bash
# Сделайте скрипты исполняемыми
chmod +x setup.sh run.sh

# Запустите установку
./setup.sh
```

Если возникнут ошибки, проверьте:
- Установлен ли Python 3.10+
- Есть ли интернет на сервере для загрузки пакетов
- Правильно ли загружены все файлы

## Шаг 8: Создание .env файла

```bash
cd /opt/telegram-bot
nano .env
```

Добавьте в файл:
```
TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
OPENAI_API_KEY=ваш_ключ_openai
```

Сохраните: `Ctrl+O`, затем `Enter`, затем `Ctrl+X`

## Шаг 9: Подготовка файла данных

```bash
# Если файл данных не существует, создайте его из примера
if [ ! -f "data/attractions.json" ]; then
    if [ -f "data/attractions.example.json" ]; then
        cp data/attractions.example.json data/attractions.json
        echo "Файл данных создан"
    else
        echo "Создайте файл data/attractions.json вручную"
    fi
fi
```

## Шаг 10: Тестовый запуск

```bash
# Запустите бота вручную для проверки
./run.sh
```

Если бот запустился и отвечает в Telegram - всё готово!

## Шаг 11: Настройка автозапуска

```bash
# Установите systemd service
cp telegram-bot.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable telegram-bot
systemctl start telegram-bot

# Проверьте статус
systemctl status telegram-bot
```

## Быстрая команда для всего процесса (если файлы уже загружены)

```bash
cd /opt/telegram-bot && \
chmod +x setup.sh run.sh && \
./setup.sh && \
echo "Создайте .env файл с токеном бота!" && \
echo "Затем запустите: ./run.sh"
```

## Полезные команды для проверки

```bash
# Проверка версии Python
python3 --version

# Проверка установленных пакетов Python
pip3 list | grep aiogram

# Проверка места на диске
df -h

# Проверка использования памяти
free -h

# Проверка запущенных процессов Python
ps aux | grep python

# Проверка открытых портов
netstat -tuln | grep :22
```

## Если что-то пошло не так

1. **Проверьте логи установки** - скрипт setup.sh покажет ошибки
2. **Проверьте интернет соединение** на сервере: `ping -c 3 google.com`
3. **Проверьте права доступа**: `ls -la /opt/telegram-bot`
4. **Проверьте версию Python**: должна быть 3.10 или выше

