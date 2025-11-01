# Скрипт проверки подключения к серверу
# Запустите в PowerShell: .\check_connection.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Диагностика подключения к серверу" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$serverIPv6 = "2a03:6f01:1:2::1:5ab1"

# 1. Проверка локального IPv6
Write-Host "[1/5] Проверка локального IPv6 (::1)..." -ForegroundColor Yellow
try {
    $result = ping -6 -n 2 ::1 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Локальный IPv6 работает" -ForegroundColor Green
    } else {
        Write-Host "✗ Локальный IPv6 не работает" -ForegroundColor Red
        Write-Host "  IPv6 может быть отключен в системе" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ Ошибка при проверке: $_" -ForegroundColor Red
}
Write-Host ""

# 2. Проверка внешнего IPv6
Write-Host "[2/5] Проверка внешнего IPv6 (ipv6.google.com)..." -ForegroundColor Yellow
try {
    $result = ping -6 -n 2 ipv6.google.com 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Внешний IPv6 работает" -ForegroundColor Green
    } else {
        Write-Host "✗ Внешний IPv6 не работает" -ForegroundColor Red
        Write-Host "  Возможно, ваш провайдер не поддерживает IPv6" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ Ошибка: $_" -ForegroundColor Red
}
Write-Host ""

# 3. Проверка сервера
Write-Host "[3/5] Проверка сервера ($serverIPv6)..." -ForegroundColor Yellow
try {
    $result = ping -6 -n 2 $serverIPv6 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Сервер доступен по IPv6" -ForegroundColor Green
    } else {
        Write-Host "✗ Сервер недоступен по IPv6" -ForegroundColor Red
        Write-Host "  Возможные причины:" -ForegroundColor Red
        Write-Host "  - Провайдер не поддерживает IPv6" -ForegroundColor Red
        Write-Host "  - IPv6 отключен в системе" -ForegroundColor Red
        Write-Host "  - Проблемы с сетью" -ForegroundColor Red
    }
} catch {
    Write-Host "✗ Ошибка: $_" -ForegroundColor Red
}
Write-Host ""

# 4. Проверка сетевых адаптеров
Write-Host "[4/5] Проверка сетевых адаптеров..." -ForegroundColor Yellow
$adapters = Get-NetAdapter | Where-Object Status -eq "Up"
$hasIPv6 = $false

foreach ($adapter in $adapters) {
    $ipv6Addresses = Get-NetIPAddress -InterfaceIndex $adapter.ifIndex -AddressFamily IPv6 -ErrorAction SilentlyContinue | 
        Where-Object { $_.IPAddress -notlike "fe80:*" -and $_.IPAddress -notlike "::1" }
    
    if ($ipv6Addresses) {
        $hasIPv6 = $true
        Write-Host "  ✓ Адаптер '$($adapter.Name)' имеет IPv6 адреса:" -ForegroundColor Green
        foreach ($addr in $ipv6Addresses) {
            Write-Host "    - $($addr.IPAddress)" -ForegroundColor Gray
        }
    }
}

if (-not $hasIPv6) {
    Write-Host "  ✗ IPv6 адреса не найдены на активных адаптерах" -ForegroundColor Red
}
Write-Host ""

# 5. Рекомендации
Write-Host "[5/5] Рекомендации:" -ForegroundColor Yellow
Write-Host ""

if ($hasIPv6 -and $LASTEXITCODE -eq 0) {
    Write-Host "✓ IPv6 работает. Можно подключаться:" -ForegroundColor Green
    Write-Host "  ssh root@$serverIPv6" -ForegroundColor Cyan
} else {
    Write-Host "⚠ Проблемы с IPv6. Варианты решения:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Включите IPv6 в Windows:" -ForegroundColor Cyan
    Write-Host "   - Откройте 'Сетевые подключения'" -ForegroundColor Gray
    Write-Host "   - Свойства адаптера -> Отметьте 'Протокол Интернета версии 6 (TCP/IPv6)'" -ForegroundColor Gray
    Write-Host ""
    Write-Host "2. Или выполните в PowerShell (от имени администратора):" -ForegroundColor Cyan
    Write-Host "   Enable-NetAdapterBinding -Name `"*`" -ComponentID ms_tcpip6" -ForegroundColor Gray
    Write-Host ""
    Write-Host "3. Запросите IPv4 адрес сервера у хостинг-провайдера:" -ForegroundColor Cyan
    Write-Host "   ssh root@<IPv4_адрес>" -ForegroundColor Gray
    Write-Host ""
    Write-Host "4. Используйте альтернативные SSH клиенты (Putty, WinSCP)" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "5. Попробуйте подключиться через WSL или Git Bash:" -ForegroundColor Cyan
    Write-Host "   ssh -6 root@$serverIPv6" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Подробная информация в файле TROUBLESHOOTING.md" -ForegroundColor Cyan
Write-Host ""

