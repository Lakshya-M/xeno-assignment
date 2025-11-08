@echo off
setlocal enabledelayedexpansion

echo [cleanup] stopping docker...
cd docker
docker compose down -v
cd ..

echo [cleanup] removing staging files...
if exist data\staging rmdir /s /q data\staging
mkdir data\staging

echo [cleanup] done.
pause
