@echo off
setlocal

set PROJECT_DIR=C:\Users\PatricioMigone\Documents\PrintMonitor
set PYTHON_EXE=%PROJECT_DIR%\venv\Scripts\python.exe
set MANAGE_PY=%PROJECT_DIR%\manage.py
set LOG_FILE=%PROJECT_DIR%\poll_log.txt

echo ================================================== >> "%LOG_FILE%"
echo [%date% %time%] Iniciando poll_printers >> "%LOG_FILE%"
echo Proyecto: %PROJECT_DIR% >> "%LOG_FILE%"
echo Python: %PYTHON_EXE% >> "%LOG_FILE%"

cd /d "%PROJECT_DIR%"

"%PYTHON_EXE%" "%MANAGE_PY%" poll_printers >> "%LOG_FILE%" 2>&1

echo [%date% %time%] Finalizado con codigo %errorlevel% >> "%LOG_FILE%"
echo. >> "%LOG_FILE%"

endlocal