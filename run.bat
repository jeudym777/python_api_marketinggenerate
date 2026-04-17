@echo off
REM Script para ejecutar la aplicación en Windows

echo.
echo ========================================
echo  Image Generator API - Startup Script
echo ========================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no está instalado o no está en PATH
    pause
    exit /b 1
)

echo [1/4] Verificando entorno virtual...
if not exist "venv" (
    echo [2/4] Creando entorno virtual...
    python -m venv venv
) else (
    echo [2/4] Entorno virtual encontrado
)

echo [3/4] Activando entorno virtual...
call venv\Scripts\activate.bat

echo [4/4] Instalando/actualizando dependencias...
pip install -r requirements.txt >nul 2>&1

if not exist ".env" (
    echo.
    echo ADVERTENCIA: Archivo .env no encontrado
    echo Copiar .env.example a .env y configurar las claves de API
    echo.
    copy .env.example .env
    echo .env creado. Por favor configura las claves de API.
    pause
)

echo.
echo ========================================
echo  Iniciando servidor...
echo ========================================
echo.
echo API disponible en: http://localhost:8000
echo Documentación: http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
