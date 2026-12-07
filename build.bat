@echo off
chcp 65001 >nul
title Build Castle Survival

:: Переходим в папку, где лежит скрипт
cd /d "%~dp0"

echo ====================================================
echo      CLEANUP AND BUILD .EXE (Castle Survival)
echo ====================================================
echo.

:: Ищем виртуальное окружение
if exist ".venv\Scripts\activate.bat" (
    set VENV_PATH=.venv
) else if exist "..\.venv\Scripts\activate.bat" (
    set VENV_PATH=..\.venv
) else (
    echo ERROR: Virtual environment .venv not found!
    pause
    exit /b
)

call "%VENV_PATH%\Scripts\activate.bat"

echo.
echo [1/4] Removing old builds and cache...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist Release rmdir /s /q Release
if exist gui_game.spec del /q gui_game.spec
if exist __pycache__ rmdir /s /q __pycache__
for /d /r %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo.
echo [2/4] Checking required folders...
if not exist assets (echo ERROR: 'assets' not found! & pause & exit /b)
if not exist data (echo ERROR: 'data' not found! & pause & exit /b)

echo.
echo [3/4] Running PyInstaller...
:: Собираем игру и сразу задаем ей нормальное имя
pyinstaller -w -F --name "Castle_Survival" --icon="icon.ico" --add-data "assets;assets" --add-data "data;data" gui_game.py

if %ERRORLEVEL% NEQ 0 (
    echo BUILD FAILED!
    pause
    exit /b
)

echo.
echo [4/4] Packaging release...
:: Создаем папку Release
mkdir Release
mkdir "Release\Castle_Survival"

:: Копируем собранный exe в папку релиза
copy "dist\Castle_Survival.exe" "Release\Castle_Survival\Castle_Survival.exe"

:: Создаем пустую папку для сохранений (чтобы игра сразу её видела)
mkdir "Release\Castle_Survival\saves"

:: Создаем текстовый файлик с инструкцией
echo Запустите Castle_Survival.exe для начала игры. > "Release\Castle_Survival\README.txt"

:: Архивируем папку с игрой
powershell -command "Compress-Archive -Path 'Release\Castle_Survival' -DestinationPath 'Release\Castle_Survival_v1.0.zip' -Force"

echo.
echo ====================================================
echo BUILD SUCCESSFUL!
echo Your game is here: Release\Castle_Survival_v1.0.zip
echo ====================================================
pause