# Скрипт сборки Castle Survival
$ErrorActionPreference = "Stop"

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "     ОЧИСТКА И СБОРКА .EXE (Castle Survival)" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/4] Удаление старых сборок и кэша..." -ForegroundColor Yellow
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue
Remove-Item -Force gui_game.spec -ErrorAction SilentlyContinue
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "✅ Старые файлы удалены." -ForegroundColor Green

Write-Host ""
Write-Host "[2/4] Проверка наличия папок..." -ForegroundColor Yellow
if (-not (Test-Path "assets")) {
    Write-Host "❌ ОШИБКА: Папка assets не найдена!" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path "data")) {
    Write-Host "❌ ОШИБКА: Папка data не найдена!" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Папки assets и data на месте." -ForegroundColor Green

Write-Host ""
Write-Host "[3/4] Запуск PyInstaller..." -ForegroundColor Yellow
pyinstaller -w -F --add-data "assets;assets" --add-data "data;data" gui_game.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ ОШИБКА СБОРКИ! Проверьте логи выше." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[4/4] Готово!" -ForegroundColor Yellow
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "🎉 Сборка успешно завершена!" -ForegroundColor Green
Write-Host "Файл находится в папке: dist\gui_game.exe" -ForegroundColor White
Write-Host "====================================================" -ForegroundColor Cyan