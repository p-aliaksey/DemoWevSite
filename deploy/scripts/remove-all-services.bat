@echo off
echo ========================================
echo    Remove all Services
echo ========================================
echo.

REM Check administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ERROR: Run script as administrator!
    pause
    exit /b 1
)

echo Stopping and removing services...

echo [1/2] Removing Backend service...
nssm stop МойСайтДемо-Backend
nssm remove МойСайтДемо-Backend confirm

echo [2/2] Removing Frontend service...
nssm stop МойСайтДемо-Frontend
nssm remove МойСайтДемо-Frontend confirm

echo.
echo ========================================
echo    All services removed!
echo ========================================
echo.
pause
