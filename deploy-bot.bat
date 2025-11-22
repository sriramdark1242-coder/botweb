@echo off
chcp 65001 >nul
title ABPS Discord Bot Deployer - Free 24/7 Hosting
echo =======================================================
echo         ABPS DISCORD BOT DEPLOYMENT SYSTEM
echo =======================================================
echo.

:MAIN_MENU
cls
echo.
echo [1] START CONTROL PANEL (Local + Public URL)
echo [2] DEPLOY TO RENDER.COM (Free 24/7 Cloud)
echo [3] DEPLOY TO REPLIT (Free Cloud IDE)
echo [4] CHECK FILES
echo [5] EXIT
echo.
set /p choice="Choose option (1-5): "

if "%choice%"=="1" goto START_PANEL
if "%choice%"=="2" goto RENDER
if "%choice%"=="3" goto REPLIT
if "%choice%"=="4" goto CHECK_FILES
if "%choice%"=="5" exit
goto MAIN_MENU

:START_PANEL
echo.
echo ============ STARTING CONTROL PANEL ============
echo.
echo Installing dependencies...
pip install flask psutil
echo.
echo Starting Control Panel Server...
python control-panel.py
goto MAIN_MENU

:RENDER
echo.
echo ============ DEPLOYING TO RENDER.COM ============
echo.
echo Steps to deploy:
echo 1. Go to https://render.com
echo 2. Sign up with GitHub
echo 3. Click "New +" -> "Web Service"
echo 4. Connect your GitHub repository with these files
echo 5. Build Command: pip install -r requirements.txt
echo 6. Start Command: python control-panel.py
echo 7. Click "Create Web Service"
echo.
echo Your bot will be available at: https://your-app-name.render.com
echo 24/7 FREE HOSTING!
echo.
pause
goto MAIN_MENU

:REPLIT
echo.
echo ============ DEPLOYING TO REPLIT ============
echo.
echo Steps:
echo 1. Go to https://replit.com
echo 2. Sign up and create new Python repl
echo 3. Upload control-panel.py and requirements.txt
echo 4. Upload your app.py and bot requirements.txt
echo 5. Click "Run"
echo 6. Get your public URL instantly!
echo.
pause
goto MAIN_MENU

:CHECK_FILES
echo.
echo ============ CURRENT FILES ============
echo.
dir /b
echo.
echo REQUIRED FILES:
echo - deploy-bot.bat (this file)
echo - control-panel.py
echo - requirements.txt
echo.
echo UPLOAD YOUR BOT FILES:
echo - app.py (your Discord bot)
echo - requirements.txt (your bot dependencies)
echo.
pause
goto MAIN_MENU