@echo off
chcp 65001 >nul
 title MetroShop x Vlad - Telegram Applications
 echo ============================================
 echo       METROSHOP x VLAD - SERVER START
 echo ============================================
 echo.
 set /p TELEGRAM_BOT_TOKEN=Вставь НОВЫЙ токен бота и нажми Enter: 
 set /p TELEGRAM_CHAT_ID=Введи свой Chat ID и нажми Enter: 
 echo.
 echo Запускаю сервер... Не закрывай это окно.
 echo Сайт будет доступен по адресу http://localhost:8000/metroshop_xvlad_pubg.html
 echo.
 python server.py
 pause
