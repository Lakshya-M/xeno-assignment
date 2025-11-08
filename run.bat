@echo off
setlocal enabledelayedexpansion
echo ==== XENO ASSIGNMENT AUTOMATION PIPELINE ====

echo [1/5] Running data validation & cleaning…
python scripts\validate_and_clean.py
if %errorlevel% neq 0 (
    echo Python step failed. Fix and rerun.
    pause
    exit /b %errorlevel%
)

echo [2/5] Starting MySQL in Docker…
cd docker
docker compose up -d
cd ..

echo [3/5] Waiting 30 seconds for MySQL to be ready…
timeout /t 30 >nul

if not exist outputs mkdir outputs

echo [4/5] Running assignment query packs…
docker exec -i xeno_mysql bash -lc "mysql -uroot -proot --force xeno < /docker-entrypoint-initdb.d/queries_part1.sql" > outputs\part1.txt
docker exec -i xeno_mysql bash -lc "mysql -uroot -proot --force xeno < /docker-entrypoint-initdb.d/queries_part2.sql" > outputs\part2.txt
docker exec -i xeno_mysql bash -lc "mysql -uroot -proot --force xeno < /docker-entrypoint-initdb.d/queries_part3.sql" > outputs\part3.txt

echo [5/5] Done.

echo.
echo ----------------------------------------------
echo MySQL
echo host: 127.0.0.1
echo port: 3306
echo user: root
echo pass: root
echo db:   xeno
echo ----------------------------------------------
echo Outputs saved to: outputs\part1.txt, outputs\part2.txt, outputs\part3.txt

pause
