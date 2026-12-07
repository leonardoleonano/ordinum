@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================================
echo   BUILD EXE - ORDINUM Smart File Organizer
echo ========================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERRORE] Python non trovato nel PATH.
    echo Installa Python da https://www.python.org e riprova.
    pause
    exit /b 1
)

echo Installazione/aggiornamento dipendenze (PyInstaller, PySide6)...
python -m pip install --upgrade pyinstaller pyside6 pypdf
if errorlevel 1 (
    echo [ERRORE] Installazione dipendenze fallita.
    pause
    exit /b 1
)

echo.
echo Compilazione in corso (richiede alcuni minuti)...
python -m PyInstaller --onefile --noconsole --clean ^
    --name ORDINUM ^
    --icon "assets\ordinum.ico" ^
    --splash "assets\splash.png" ^
    --add-data "assets;assets" ^
    riordino_app.py
if errorlevel 1 (
    echo [ERRORE] Build fallita.
    pause
    exit /b 1
)

echo.
echo ========================================================
echo   FATTO! L'eseguibile e' in:  dist\ORDINUM.exe
echo   Puoi copiarlo dove vuoi, non richiede Python.
echo ========================================================
pause
