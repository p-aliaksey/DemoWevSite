# Инструкция по настройке служб Windows Server

## Обзор

Данная инструкция описывает настройку автоматического запуска backend и frontend приложений **Мой сайт Демо** как служб Windows Server. Это позволяет приложениям запускаться автоматически при перезагрузке сервера и работать в фоновом режиме без необходимости постоянного подключения пользователя.

## Что будет настроено

- **Backend служба** - Node.js API сервер на порту 4000
- **Frontend служба** - Next.js приложение на порту 3000
- **IIS конфигурация** - проксирование запросов через IIS
- **Автоматический запуск** - службы запускаются при старте системы

## Предварительные требования
- Windows Server 2016/2019/2022
- Node.js установлен на сервере
- Права администратора
- NSSM (Non-Sucking Service Manager) - скачать с https://nssm.cc/download

## 1. Установка NSSM

1. Скачайте NSSM с официального сайта: https://nssm.cc/download
2. Распакуйте архив в папку `C:\nssm\`
3. Добавьте `C:\nssm\win64\` в переменную PATH (или используйте полный путь)

## 2. Настройка Backend службы

### 2.1 Создание службы
```cmd
nssm install МойСайтДемо-Backend
```

### 2.2 Настройка параметров службы
В открывшемся окне NSSM укажите:

**Application tab:**
- Path: `C:\Program Files\nodejs\node.exe`
- Startup directory: `C:\ваша_папка\wwwroot\backend` (замените на ваш путь)
- Arguments: `src\index.js`

**Details tab:**
- Display name: `МойСайтДемо Backend Service`
- Description: `Backend service for МойСайтДемо application`
- Startup type: `Automatic`

**Log on tab:**
- Log on as: `Local System account` (или учетная запись с правами администратора)

**Dependencies tab:**
- Добавьте зависимости: `IIS Admin Service`, `World Wide Web Publishing Service`

### 2.3 Запуск службы
```cmd
nssm start МойСайтДемо-Backend
```

## 3. Настройка Frontend службы

### 3.1 Сборка frontend приложения
```cmd
cd frontend
npm run build
```

### 3.2 Создание службы
```cmd
nssm install МойСайтДемо-Frontend
```

### 3.3 Настройка параметров службы
**Application tab:**
- Path: `C:\Program Files\nodejs\node.exe`
- Startup directory: `C:\ваша_папка\wwwroot\frontend` (замените на ваш путь)
- Arguments: `node_modules\.bin\next start -p 3000`

**Details tab:**
- Display name: `МойСайтДемо Frontend Service`
- Description: `Frontend service for МойСайтДемо application`
- Startup type: `Automatic`

**Log on tab:**
- Log on as: `Local System account`

**Dependencies tab:**
- Добавьте зависимость: `МойСайтДемо-Backend`

### 3.4 Запуск службы
```cmd
nssm start МойСайтДемо-Frontend
```

## 4. Настройка IIS для проксирования

### 4.1 Установка URL Rewrite Module
Скачайте и установите IIS URL Rewrite Module с официального сайта Microsoft.

### 4.2 Создание сайта в IIS
1. Откройте IIS Manager
2. Создайте новый сайт:
   - **Site name**: `1C-ConfigurationDemo` (или ваше название)
   - **Physical path**: `C:\ваша_папка\wwwroot\frontend\out` (путь к собранному frontend приложению)
   - **Port**: `80` (HTTP) и `443` (HTTPS)
3. Настройте SSL сертификат для HTTPS (см. раздел 9.2)
4. Добавьте привязки:
   - HTTP: `ваша-ссылка.by:80` (замените на ваш домен)
   - HTTPS: `ваша-ссылка.by:86` (замените на ваш домен и порт)

### 4.3 Настройка URL Rewrite
Создайте файл `web.config` в корне сайта:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <system.webServer>
    <rewrite>
      <rules>
        <!-- Проксирование API запросов на backend -->
        <rule name="Backend API" stopProcessing="true">
          <match url="^api/(.*)" />
          <action type="Rewrite" url="http://localhost:4000/api/{R:1}" />
        </rule>
        
        <!-- Проксирование всех остальных запросов на frontend -->
        <rule name="Frontend" stopProcessing="true">
          <match url=".*" />
          <action type="Rewrite" url="http://localhost:3000/{R:0}" />
        </rule>
      </rules>
    </rewrite>
    
    <!-- Настройки безопасности для HTTPS -->
    <httpProtocol>
      <customHeaders>
        <add name="Strict-Transport-Security" value="max-age=31536000; includeSubDomains" />
        <add name="X-Content-Type-Options" value="nosniff" />
        <add name="X-Frame-Options" value="SAMEORIGIN" />
      </customHeaders>
    </httpProtocol>
  </system.webServer>
</configuration>
```

## 5. Настройка переменных окружения

### 5.1 Backend (.env файл)
Создайте файл `C:\ваша_папка\wwwroot\backend\.env`:
```
PORT=4000
NODE_ENV=production
```

### 5.2 Frontend (.env.local файл)
Создайте файл `C:\ваша_папка\wwwroot\frontend\.env.local`:
```
NEXT_PUBLIC_BACKEND_URL=http://localhost:4000
```

## 6. Автоматические скрипты

### 6.1 Автоматическая настройка через скрипты

Для автоматической настройки всех служб используйте готовые скрипты из папки `deploy/scripts/`:

**setup-all-services.bat** - Полная автоматическая настройка:
- Проверка предварительных условий
- Создание и настройка служб
- Запуск служб
- Проверка работоспособности

```cmd
# Установите переменную окружения с путем к вашей папке развертывания
set DEPLOY_PATH=C:\ваша_папка\wwwroot

# Запустите от имени администратора
cd deploy\scripts
setup-all-services.bat
```

**remove-all-services.bat** - Удаление всех служб:
```cmd
# Запустите от имени администратора
cd deploy\scripts
remove-all-services.bat
```

**check-services.bat** - Проверка статуса служб и портов:
```cmd
# Запустите от имени администратора
cd deploy\scripts
check-services.bat
```

**Важно:** Перед запуском `setup-all-services.bat` установите переменную окружения `DEPLOY_PATH` с путем к вашей папке развертывания, например:
```cmd
set DEPLOY_PATH=C:\ваша_папка\wwwroot
```

### 6.2 Ручные команды управления
```cmd
# Запуск служб
nssm start МойСайтДемо-Backend
nssm start МойСайтДемо-Frontend

# Остановка служб
nssm stop МойСайтДемо-Backend
nssm stop МойСайтДемо-Frontend

# Перезапуск служб
nssm restart МойСайтДемо-Backend
nssm restart МойСайтДемо-Frontend

# Удаление служб
nssm remove МойСайтДемо-Backend confirm
nssm remove МойСайтДемо-Frontend confirm
```

### 6.2 Просмотр логов
```cmd
# Просмотр логов службы
nssm get МойСайтДемо-Backend AppStdout
nssm get МойСайтДемо-Frontend AppStdout

# Изменение пути к логам
nssm set МойСайтДемо-Backend AppStdout "C:\ваша_папка\wwwroot\logs\my-site-demo-backend.log"
nssm set МойСайтДемо-Frontend AppStdout "C:\ваша_папка\wwwroot\logs\my-site-demo-frontend.log"
```

## 7. Мониторинг и диагностика

### 7.1 Проверка статуса служб
```cmd
sc query МойСайтДемо-Backend
sc query МойСайтДемо-Frontend
```

### 7.2 Проверка портов
```cmd
netstat -an | findstr :3000
netstat -an | findstr :4000
```

### 7.3 Тестирование API
```cmd
curl http://localhost:4000/health
curl http://localhost:4000/api/sites
```

## 8. Автоматическое обновление

### 8.1 Создание скрипта обновления
Создайте файл `update.bat`:
```batch
@echo off
REM Установите путь к вашему проекту
set PROJECT_PATH=C:\ваша_папка\проект
set DEPLOY_PATH=C:\ваша_папка\wwwroot

cd /d "%PROJECT_PATH%"

echo Остановка служб...
nssm stop МойСайтДемо-Frontend
nssm stop МойСайтДемо-Backend

echo Обновление кода...
git pull

echo Установка зависимостей...
cd backend
npm install
cd ..\frontend
npm install

echo Сборка frontend...
npm run build

echo Копирование файлов в папку развертывания...
xcopy /E /I /Y backend "%DEPLOY_PATH%\backend"
xcopy /E /I /Y frontend "%DEPLOY_PATH%\frontend"

echo Запуск служб...
nssm start МойСайтДемо-Backend
nssm start МойСайтДемо-Frontend

echo Обновление завершено!
```

### 8.2 Настройка Task Scheduler
1. Откройте Task Scheduler
2. Создайте новую задачу:
   - Trigger: Daily в нужное время
   - Action: Запуск `update.bat`
   - Run as: Administrator

## 9. Безопасность

### 9.1 Firewall настройки
Разрешите входящие соединения на порты 80 и 443 (если используете HTTPS).

### 9.2 SSL сертификат
Для HTTPS настройте SSL сертификат в IIS:

1. **Получение сертификата:**
   - Используйте Let's Encrypt для бесплатного сертификата
   - Или купите коммерческий сертификат
   - Или создайте самоподписанный сертификат для тестирования

2. **Установка сертификата:**
   - Откройте IIS Manager
   - Выберите сервер → Server Certificates
   - Import → выберите файл сертификата
   - Введите ваш пароль (если есть)

3. **Привязка к сайту:**
   - Выберите сайт `1C-ConfigurationDemo` (или ваше название)
   - Bindings → Add
   - Type: `https`
   - Port: `86` (или другой порт по вашему выбору)
   - SSL Certificate: выберите установленный сертификат
   - Host name: `ваша-ссылка.by` (замените на ваш домен)

## 10. Резервное копирование

### 10.1 Автоматическое резервное копирование
Настройте регулярное резервное копирование следующих папок:
- `C:\ваша_папка\wwwroot` - файлы приложения
- Конфигурация IIS (экспорт через IIS Manager)
- Файлы логов (если настроены)

### 10.2 Конфигурация IIS
Экспортируйте конфигурацию сайта через IIS Manager для быстрого восстановления.

## Устранение неполадок

### Проблема: Служба не запускается
- Проверьте логи через NSSM
- Убедитесь, что Node.js установлен и доступен
- Проверьте права доступа к папкам

### Проблема: API не отвечает
- Проверьте, что backend служба запущена
- Проверьте порт 4000
- Проверьте настройки URL Rewrite

### Проблема: Frontend не загружается
- Проверьте, что frontend служба запущена
- Проверьте порт 3000
- Убедитесь, что приложение собрано (`npm run build`)

## Контакты
При возникновении проблем обращайтесь к вашему администратору системы.