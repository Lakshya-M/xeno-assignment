#!/usr/bin/env bash
set -e
echo "==== XENO ASSIGNMENT AUTOMATION PIPELINE ===="
echo "[1/3] Running data validation & cleaning…"
python3 scripts/validate_and_clean.py
echo "[2/3] Starting MySQL in Docker…"
cd docker
docker compose up -d
cd ..
echo "[3/3] Pipeline complete."
echo ""
echo "----------------------------------------------"
echo "MySQL"
echo "host: localhost"
echo "port: 3306"
echo "user: root"
echo "pass: root"
echo "db:   xeno"
echo "----------------------------------------------"
echo ""
echo "Cleaned file:"
echo "   data/staging/staging_valid.csv"
echo ""
echo "SQL answers:"
echo "   sql/queries_part1.sql"
echo "   sql/queries_part2.sql"
echo "   sql/queries_part3.sql"
echo "----------------------------------------------"
