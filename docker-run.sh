#!/usr/bin/env bash
set -e

echo "================================================================="
echo " Building & Launching Model Fusion Docker Image v0.1"
echo "================================================================="

# Build Docker image
docker build -t model-fusion:0.1 .

echo ""
echo "[*] Image model-fusion:0.1 built successfully!"
echo "[*] Starting container via docker compose..."

# Launch container
docker compose up -d

echo ""
echo "================================================================="
echo " MODEL FUSION COMMAND CENTER (v0.1) IS RUNNING AT:"
echo "    http://localhost:8000"
echo "================================================================="
