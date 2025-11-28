@echo off
echo ========================================
echo    Services Status
echo ========================================
echo.

echo [1/2] Backend Service (port 4000):
sc query МойСайтДемо-Backend
echo.

echo [2/2] Frontend Service (port 3000):
sc query МойСайтДемо-Frontend
echo.

echo ========================================
echo    Port Check
echo ========================================
echo.

echo Check port 4000 (Backend):
netstat -an | findstr :4000
echo.

echo Check port 3000 (Frontend):
netstat -an | findstr :3000
echo.

echo ========================================
echo    Test URLs
echo ========================================
echo.
echo Backend: http://localhost:4000/
echo Frontend: http://localhost:3000/
echo Backend API: http://localhost:4000/api/sites
echo Backend Health: http://localhost:4000/health
echo.

pause
