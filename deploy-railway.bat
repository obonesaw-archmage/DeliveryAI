@echo off
REM Quick deployment script for Railway (Windows)

echo ===========================================
echo DeliveryAI - Railway Deployment Script
echo ===========================================
echo.

REM Check if git is initialized
if not exist .git (
    echo Initializing git repository...
    git init
    git add .
    git commit -m "Initial commit - DeliveryAI platform"
)

REM Check if Railway CLI is installed
where railway >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Railway CLI not found!
    echo Install it with: npm i -g @railway/cli
    pause
    exit /b 1
)

echo Logging into Railway...
call railway login

echo Creating new Railway project...
call railway init

echo.
echo Please complete these steps in the Railway dashboard:
echo 1. Add PostgreSQL database
echo 2. Add Redis database  
echo 3. Create backend service ^(root: backend^)
echo 4. Create frontend service ^(root: frontend^)
echo.
echo Press any key when ready to continue...
pause >nul

echo Linking project...
call railway link

echo Seeding database...
call railway run python -m app.seed_data

echo.
echo ========================================
echo Deployment configuration complete!
echo ========================================
echo.
echo Your services will be available at:
echo   Backend:  https://[project-name]-backend.up.railway.app
echo   Frontend: https://[project-name]-frontend.up.railway.app
echo.
echo Don't forget to:
echo   1. Update CORS_ORIGINS in backend with frontend URL
echo   2. Update VITE_API_URL in frontend with backend URL
echo   3. Redeploy both services
echo.
echo Happy deploying!
echo.
pause
