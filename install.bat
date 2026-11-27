@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   CoverForge - установка
echo ============================================
if not exist ".venv\Scripts\python.exe" (
    echo Создаю виртуальное окружение...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo Python не найден. Установите Python 3.10+ с python.org
        echo и повторите запуск.
        pause
        exit /b 1
    )
)
echo Устанавливаю зависимости...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Ошибка установки зависимостей.
    pause
    exit /b 1
)
echo.
echo Готово! Запускайте run.bat
pause
