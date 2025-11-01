# Инструкция по загрузке файлов на сервер

## Способ 1: SCP с правильным синтаксисом для IPv6

Для IPv6 адреса нужно использовать квадратные скобки:

```bash
# В Git Bash, PowerShell или WSL на Windows
cd C:\Users\user\OneDrive\Документы\_prodevlab

# Правильная команда для IPv6
scp -r * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

**Или с явным указанием IPv6:**
```bash
scp -6 -r * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

## Способ 2: Если SCP не работает (проблемы с IPv6)

### Вариант A: Использовать WinSCP

1. Скачайте [WinSCP](https://winscp.net/eng/download.php)
2. Запустите WinSCP
3. Настройте соединение:
   - **Протокол:** SFTP
   - **Имя хоста:** `2a03:6f01:1:2::1:5ab1`
   - **Порт:** 22
   - **Имя пользователя:** root
   - **Пароль:** (ваш пароль)
4. Нажмите "Войти"
5. Перетащите файлы из локальной папки в `/opt/telegram-bot/` на сервере

### Вариант B: Использовать FileZilla

1. Скачайте [FileZilla Client](https://filezilla-project.org/download.php?type=client)
2. Запустите FileZilla
3. Введите данные:
   - **Хост:** `sftp://2a03:6f01:1:2::1:5ab1`
   - **Пользователь:** root
   - **Пароль:** (ваш пароль)
   - **Порт:** 22
4. Нажмите "Быстрое соединение"
5. Перетащите файлы

### Вариант C: Использовать WSL (Windows Subsystem for Linux)

Если у вас установлен WSL:

```bash
# В WSL терминале
cd /mnt/c/Users/user/OneDrive/Документы/_prodevlab

# Загрузка файлов
scp -r * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

### Вариант D: Создать файлы напрямую на сервере

Если загрузка затруднена, можно создать основные файлы вручную на сервере через `nano`:

```bash
# На сервере
cd /opt/telegram-bot

# Создайте основные файлы через nano
nano requirements.txt
# Скопируйте содержимое из локального файла

nano setup.sh
# Скопируйте содержимое из локального файла

# И так далее для остальных файлов
```

### Вариант E: Использовать Git (если есть репозиторий)

Если проект находится в Git репозитории:

```bash
# На сервере
cd /opt
git clone <URL_вашего_репозитория> telegram-bot
cd telegram-bot
```

## Способ 3: Использовать rsync (если доступен)

```bash
# С локального компьютера
rsync -avz -e "ssh -6" * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

## Какие файлы нужно загрузить

Обязательные файлы:
- `requirements.txt`
- `setup.sh`
- `run.sh`
- `src/` (вся папка)
- `data/` (вся папка)
- `telegram-bot.service`

Опциональные файлы:
- `DEPLOY.md`
- `QUICK_START.md`
- `SERVER_PREPARE.md`
- `.gitignore`

**НЕ загружайте:**
- `venv/` (создастся на сервере)
- `.env` (создадите на сервере)
- `__pycache__/` (автоматически создастся)
- Файлы Windows (`.bat`)

## Проверка загрузки на сервере

После загрузки, на сервере выполните:

```bash
cd /opt/telegram-bot
ls -la

# Должны быть видны:
# - requirements.txt
# - setup.sh
# - run.sh
# - src/
# - data/
# - telegram-bot.service
```

## Если файлы загружены успешно

```bash
cd /opt/telegram-bot

# Сделайте скрипты исполняемыми
chmod +x setup.sh run.sh

# Проверьте структуру проекта
tree -L 2  # или просто ls -R

# Запустите установку
./setup.sh
```

## Решение проблем с SCP

### Проблема: "ssh: Could not resolve hostname"

**Решение:** Используйте квадратные скобки для IPv6:
```bash
scp -r * root@[2a03:6f01:1:2::1:5ab1]:/opt/telegram-bot/
```

### Проблема: "Permission denied"

**Решение:** Убедитесь, что директория существует и доступна:
```bash
# На сервере
mkdir -p /opt/telegram-bot
chmod 755 /opt/telegram-bot
```

### Проблема: "Connection refused" или таймаут

**Решения:**
1. Проверьте, что SSH сервис работает на сервере
2. Проверьте файрвол (на сервере: `systemctl status ssh` или `systemctl status sshd`)
3. Попробуйте использовать графический клиент (WinSCP/FileZilla)
4. Запросите IPv4 адрес у хостинг-провайдера

