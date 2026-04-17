#!/bin/bash

# Script para ejecutar la aplicación en Linux/Mac

echo ""
echo "========================================"
echo " Image Generator API - Startup Script"
echo "========================================"
echo ""

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 no está instalado o no está en PATH"
    exit 1
fi

echo "[1/4] Verificando entorno virtual..."
if [ ! -d "venv" ]; then
    echo "[2/4] Creando entorno virtual..."
    python3 -m venv venv
else
    echo "[2/4] Entorno virtual encontrado"
fi

echo "[3/4] Activando entorno virtual..."
source venv/bin/activate

echo "[4/4] Instalando/actualizando dependencias..."
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
    echo ""
    echo "ADVERTENCIA: Archivo .env no encontrado"
    echo "Copiar .env.example a .env y configurar las claves de API"
    echo ""
    cp .env.example .env
    echo ".env creado. Por favor configura las claves de API."
fi

echo ""
echo "========================================"
echo " Iniciando servidor..."
echo "========================================"
echo ""
echo "API disponible en: http://localhost:8000"
echo "Documentación: http://localhost:8000/docs"
echo ""

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
