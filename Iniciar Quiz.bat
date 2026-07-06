@echo off
chcp 65001 >nul
title Quiz de Area Bajo/Entre Curvas
cd /d "%~dp0"

echo ============================================
echo   Quiz de Area Bajo/Entre Curvas
echo   Proyecto de Calculo Integral
echo ============================================
echo.

REM --- 1. Crear el entorno virtual si no existe ---
if not exist "venv\Scripts\python.exe" (
    echo [1/4] Creando entorno virtual por primera vez...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo ERROR: No se pudo crear el entorno. Asegurate de tener Python instalado.
        echo Descargalo en https://www.python.org/downloads/ y marca "Add to PATH".
        echo.
        pause
        exit /b 1
    )
) else (
    echo [1/4] Entorno virtual encontrado.
)

set "PY=venv\Scripts\python.exe"

REM --- 2. Instalar / actualizar dependencias ---
echo [2/4] Verificando dependencias (puede tardar la primera vez)...
"%PY%" -m pip install --quiet --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR: Fallo la instalacion de dependencias.
    echo.
    pause
    exit /b 1
)

REM --- 3. Generar el banco de preguntas si no existe ---
if not exist "quiz_bank.json" (
    echo [3/4] Generando el banco de preguntas...
    "%PY%" scripts\build_quiz_bank.py
) else (
    echo [3/4] Banco de preguntas encontrado.
)

REM --- 4. Abrir el navegador y arrancar el servidor ---
echo [4/4] Iniciando el servidor...
echo.
echo   Abriendo http://localhost:5000 en tu navegador.
echo   Para DETENER el servidor: cierra esta ventana o presiona Ctrl+C.
echo.

start "" cmd /c "timeout /t 3 >nul & start http://localhost:5000"

"%PY%" app.py

echo.
echo El servidor se detuvo.
pause
