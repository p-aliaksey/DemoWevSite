@echo off
echo ========================================
echo    Install all Services
echo ========================================
echo.
echo IMPORTANT: Set DEPLOY_PATH variable before running!
echo Example: set DEPLOY_PATH=C:\ваша_папка\wwwroot
echo.
if "%DEPLOY_PATH%"=="" (
    echo ERROR: DEPLOY_PATH variable is not set!
    echo Please set it to your deployment directory
    echo Example: set DEPLOY_PATH=C:\ваша_папка\wwwroot
    pause
    exit /b 1
)

REM Check administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Run script as administrator!
    pause
    exit /b 1
)

echo [1/2] Installing Backend service...
call :install-backend-service
if %errorLevel% neq 0 (
    echo ERROR: Failed to install Backend service
    pause
    exit /b 1
)

echo [2/2] Installing Frontend service...
call :install-frontend-service
if %errorLevel% neq 0 (
    echo ERROR: Failed to install Frontend service
    pause
    exit /b 1
)

echo [3/3] Starting all services...
call :start-all-services

echo.
echo ========================================
echo    All services installed and started!
echo ========================================
echo.
echo Services:
echo - МойСайтДемо-Backend (port 4000)
echo - МойСайтДемо-Frontend (port 3000)
echo.
echo Check status:
sc query МойСайтДемо-Backend
sc query МойСайтДемо-Frontend
echo.
pause
exit /b 0

:install-backend-service
echo Installing Backend service...

REM Check if file exists
if not exist "%DEPLOY_PATH%\backend\src\index.js" (
    echo ERROR: File %DEPLOY_PATH%\backend\src\index.js not found!
    echo Please check DEPLOY_PATH and ensure files are deployed
    goto :error
)

nssm install МойСайтДемо-Backend "node"
if %errorLevel% neq 0 goto :error

nssm set МойСайтДемо-Backend AppDirectory "%DEPLOY_PATH%\backend"
nssm set МойСайтДемо-Backend AppParameters "src\index.js"
nssm set МойСайтДемо-Backend DisplayName "МойСайтДемо Backend Service"
nssm set МойСайтДемо-Backend Description "Backend API service for МойСайтДемо"
nssm set МойСайтДемо-Backend Start SERVICE_AUTO_START
nssm set МойСайтДемо-Backend AppStdout "%DEPLOY_PATH%\logs\backend.log"
nssm set МойСайтДемо-Backend AppStderr "%DEPLOY_PATH%\logs\backend-error.log"

REM Create logs directory
if not exist "%DEPLOY_PATH%\logs" mkdir "%DEPLOY_PATH%\logs"

echo Backend service installed
goto :eof

:install-frontend-service
echo Installing Frontend service...

REM Check if file exists (check for next start script or server.js)
if not exist "%DEPLOY_PATH%\frontend\node_modules\.bin\next.cmd" (
    if not exist "%DEPLOY_PATH%\frontend\server.js" (
        echo ERROR: Frontend files not found in %DEPLOY_PATH%\frontend!
        echo Please check DEPLOY_PATH and ensure frontend is built
        goto :error
    )
)

nssm install МойСайтДемо-Frontend "node"
if %errorLevel% neq 0 goto :error

nssm set МойСайтДемо-Frontend AppDirectory "%DEPLOY_PATH%\frontend"
nssm set МойСайтДемо-Frontend AppParameters "node_modules\.bin\next start -p 3000"
nssm set МойСайтДемо-Frontend DisplayName "МойСайтДемо Frontend Service"
nssm set МойСайтДемо-Frontend Description "Frontend service for МойСайтДемо"
nssm set МойСайтДемо-Frontend Start SERVICE_AUTO_START
nssm set МойСайтДемо-Frontend AppStdout "%DEPLOY_PATH%\logs\frontend.log"
nssm set МойСайтДемо-Frontend AppStderr "%DEPLOY_PATH%\logs\frontend-error.log"

echo Frontend service installed
goto :eof

:start-all-services
echo Starting Backend service...
nssm start МойСайтДемо-Backend
timeout /t 3 /nobreak >nul

echo Starting Frontend service...
nssm start МойСайтДемо-Frontend
timeout /t 3 /nobreak >nul

goto :eof

:error
echo ERROR installing service
exit /b 1
