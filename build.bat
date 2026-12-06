@echo off
chcp 65001 >nul
title Build Castle Survival
echo ====================================================
echo      CLEANUP AND BUILD .EXE (Castle Survival)
echo ====================================================
echo.

echo [1/4] Removing old builds and cache...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist gui_game.spec del /q gui_game.spec
if exist __pycache__ rmdir /s /q __pycache__
for /d /r %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"

echo.
echo [2/4] Checking required folders...
if not exist assets (
    echo ERROR: 'assets' folder not found!
    pause
    exit /b
)
if not exist data (
    echo ERROR: 'data' folder not found!
    pause
    exit /b
)
echo OK: 'assets' and 'data' folders are present.

echo.
echo [3/4] Running PyInstaller...
pyinstaller -w -F --add-data "assets;assets" --add-data "data;data" gui_game.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo BUILD FAILED! Check the logs above.
    pause
    exit /b
)

echo.
echo [4/4] Done!
echo ====================================================
echo BUILD SUCCESSFUL!
echo File is located in: dist\gui_game.exe
echo ====================================================
pause