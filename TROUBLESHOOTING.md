# Устранение проблем с подключением

## Проблема: Не удается подключиться к серверу по IPv6

### Симптомы
```
PING: сбой передачи. Общий сбой.
```

### Решения

#### 1. Проверка поддержки IPv6 на Windows

Откройте PowerShell от имени администратора и выполните:

```powershell
# Проверка конфигурации IPv6
Get-NetAdapterBinding | Where-Object {$_.ComponentID -eq "ms_tcpip6"}

# Включение IPv6 для всех адаптеров (если отключен)
Enable-NetAdapterBinding -Name "*" -ComponentID ms_tcpip6
```

Проверка наличия IPv6 адреса:
```powershell
ipconfig
```
Ищите строки с "IPv6 Address" (не "Temporary IPv6 Address").

#### 2. Проверка подключения к IPv6 интернету

```powershell
# Пинг локального адреса (должен работать)
ping -6 ::1

# Пинг Google IPv6
ping -6 ipv6.google.com

# Если не работает - у вашего провайдера может не быть поддержки IPv6
```

#### 3. Проверка брандмауэра

Откройте "Брандмауэр Защитника Windows" и убедитесь, что разрешены:
- Входящие правила для ICMPv6
- Исходящие подключения для SSH

#### 4. Использование альтернативного подключения

**Вариант A: Получить IPv4 адрес сервера**

Свяжитесь с хостинг-провайдером и запросите IPv4 адрес сервера, затем:
```bash
ssh root@<IPv4_адрес>
```

**Вариант B: Использовать туннель**

Если у провайдера есть туннель IPv6, настройте его согласно инструкциям провайдера.

**Вариант C: Использовать VPN с поддержкой IPv6**

Подключитесь к VPN с поддержкой IPv6 и попробуйте подключиться снова.

#### 5. Проверка через другой инструмент

Вместо `ping` попробуйте прямое SSH подключение:
```bash
# В Git Bash, WSL или Linux
ssh -v root@2a03:6f01:1:2::1:5ab1
```

Флаг `-v` покажет подробную информацию о процессе подключения.

#### 6. Использование Putty или другого SSH клиента

1. Скачайте [Putty](https://www.putty.org/)
2. В настройках подключения:
   - Host Name: `2a03:6f01:1:2::1:5ab1`
   - Port: `22`
   - Connection type: `SSH`
   - В разделе "Connection" → "Proxy" можно настроить прокси если нужно

#### 7. Проверка через онлайн сервисы

Используйте веб-SSH клиенты или попробуйте подключиться с другого устройства/сети.

### Быстрая проверка сети

Создайте файл `check_connection.ps1`:

```powershell
# Проверка IPv6 на Windows
Write-Host "=== Проверка IPv6 ===" -ForegroundColor Cyan
Write-Host "Локальный IPv6 (::1):"
ping -6 -n 2 ::1

Write-Host "`nGoogle IPv6:"
ping -6 -n 2 ipv6.google.com

Write-Host "`nСервер:"
ping -6 -n 2 2a03:6f01:1:2::1:5ab1

Write-Host "`n=== Сетевые адаптеры ===" -ForegroundColor Cyan
Get-NetAdapter | Where-Object Status -eq "Up" | ForEach-Object {
    $adapter = $_
    Write-Host "`n$($adapter.Name):" -ForegroundColor Yellow
    Get-NetIPAddress -InterfaceIndex $adapter.ifIndex | 
        Where-Object AddressFamily -eq "IPv6" | 
        Select-Object IPAddress
}
```

Запустите:
```powershell
.\check_connection.ps1
```

## Проблема: SSH подключается, но соединение разрывается

### Решения

1. **Увеличьте таймаут SSH:**
   ```bash
   ssh -o ServerAliveInterval=60 root@2a03:6f01:1:2::1:5ab1
   ```

2. **Используйте keep-alive:**
   ```bash
   ssh -o ServerAliveCountMax=3 -o ServerAliveInterval=60 root@2a03:6f01:1:2::1:5ab1
   ```

3. **Добавьте в `~/.ssh/config`:**
   ```
   Host telegram-bot-server
       HostName 2a03:6f01:1:2::1:5ab1
       User root
       ServerAliveInterval 60
       ServerAliveCountMax 3
   ```

## Проблема: Бот не запускается после развертывания

### Диагностика

1. **Проверьте логи:**
   ```bash
   journalctl -u telegram-bot -n 50
   ```

2. **Проверьте .env файл:**
   ```bash
   cat /opt/telegram-bot/.env
   ```

3. **Проверьте права доступа:**
   ```bash
   ls -la /opt/telegram-bot/.env
   ls -la /opt/telegram-bot/venv/bin/python
   ```

4. **Запустите вручную:**
   ```bash
   cd /opt/telegram-bot
   source venv/bin/activate
   python src/app.py
   ```

## Проблема: Бот не отвечает в Telegram

### Проверки

1. **Токен бота правильный:**
   ```bash
   # На сервере проверьте
   curl https://api.telegram.org/bot<ВАШ_ТОКЕН>/getMe
   ```

2. **Бот запущен:**
   ```bash
   systemctl status telegram-bot
   ```

3. **Нет ошибок в логах:**
   ```bash
   journalctl -u telegram-bot -f
   ```

## Получение помощи

Если проблема не решается:
1. Проверьте логи системы: `journalctl -xe`
2. Проверьте статус службы: `systemctl status telegram-bot`
3. Проверьте сетевые подключения: `netstat -tulpn`
4. Обратитесь к администратору сервера или хостинг-провайдеру

