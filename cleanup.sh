#!/usr/bin/env bash
set -e

echo "[cleanup] stopping docker..."
cd docker
docker compose down -v
cd ..

echo "[cleanup] removing staging files..."
rm -rf data/staging/*

echo "[cleanup] done."
