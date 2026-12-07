@echo off
chcp 65001 >nul
cd /d "%~dp0"

:MENU_CARTELLA
cls
echo ========================================================
echo   GESTIONE RIORDINO CARTELLA
echo ========================================================
echo.
echo Quale cartella vuoi organizzare?
echo.
echo   [1] Downloads (%USERPROFILE%\Downloads)
echo   [2] Documenti (%USERPROFILE%\Documents)
echo   [3] Altro (inserisci il percorso completo)
echo   [0] Esci
echo.
set /p "SCELTA_DIR=Inserisci il numero (1, 2, 3 o 0): "

if "%SCELTA_DIR%"=="0" exit /b
if "%SCELTA_DIR%"=="1" (
    set "TARGET_DIR=%USERPROFILE%\Downloads"
    goto VERIFICA_CARTELLA
)
if "%SCELTA_DIR%"=="2" (
    set "TARGET_DIR=%USERPROFILE%\Documents"
    goto VERIFICA_CARTELLA
)
if "%SCELTA_DIR%"=="3" (
    echo.
    set /p "TARGET_DIR=Incolla o scrivi il percorso completo della cartella: "
    goto VERIFICA_CARTELLA
)

echo.
echo Scelta non valida. Riprova...
timeout /t 2 >nul
goto MENU_CARTELLA

:VERIFICA_CARTELLA
:: Rimuove eventuali virgolette inserite dall'utente (es. trascinando la cartella)
set "TARGET_DIR=%TARGET_DIR:"=%"

if not exist "%TARGET_DIR%\" (
    echo.
    echo [ERRORE] La cartella "%TARGET_DIR%" non esiste o non e accessibile!
    echo.
    pause
    goto MENU_CARTELLA
)

:MENU_SCRIPT
cls
echo ========================================================
echo   CARTELLA SELEZIONATA: %TARGET_DIR%
echo ========================================================
echo.
echo Quale script Python vuoi avviare?
echo.
echo   [1] Riordina FILE (organizza_file.py)
echo   [2] Riordina CARTELLE (organizza_cartelle_2.py)
echo   [0] Cambia cartella
echo.
set /p "SCELTA_SCRIPT=Inserisci il numero (1, 2 o 0): "

if "%SCELTA_SCRIPT%"=="0" goto MENU_CARTELLA
if "%SCELTA_SCRIPT%"=="1" (
    set "SCRIPT_NAME=organizza_file.py"
    goto MENU_DRYRUN
)
if "%SCELTA_SCRIPT%"=="2" (
    set "SCRIPT_NAME=organizza_cartelle_2.py"
    goto MENU_DRYRUN
)

echo.
echo Scelta non valida. Riprova...
timeout /t 2 >nul
goto MENU_SCRIPT

:MENU_DRYRUN
cls
echo ========================================================
echo   CARTELLA: %TARGET_DIR%
echo   SCRIPT:   %SCRIPT_NAME%
echo ========================================================
echo.
if not exist "%SCRIPT_NAME%" (
    echo [ERRORE] Il file "%SCRIPT_NAME%" non si trova in questa directory!
    echo Assicurati che il file .bat e gli script .py siano nella stessa cartella.
    echo.
    pause
    goto MENU_SCRIPT
)

echo Vuoi eseguire in modalita DRY_RUN (anteprima) o REALE?
echo.
echo   [1] DRY_RUN = True  (Anteprima sicura, genera solo il log)
echo   [2] DRY_RUN = False (Spostamento REALE dei file/cartelle)
echo   [0] Torna indietro
echo.
set /p "SCELTA_MODE=Inserisci il numero (1, 2 o 0): "

if "%SCELTA_MODE%"=="0" goto MENU_SCRIPT
if "%SCELTA_MODE%"=="1" (
    set "DRY_VAL=True"
    goto ESEGUI
)
if "%SCELTA_MODE%"=="2" (
    set "DRY_VAL=False"
    goto ESEGUI
)

echo.
echo Scelta non valida. Riprova...
timeout /t 2 >nul
goto MENU_DRYRUN

:ESEGUI
cls
echo ========================================================
echo   AVVIO IN CORSO
echo   Cartella: %TARGET_DIR%
echo   Script:   %SCRIPT_NAME%
echo   DRY_RUN:  %DRY_VAL%
echo ========================================================
echo.

:: Aggiorna DRY_RUN e DOWNLOADS_DIR / DOWNLOAD_PATH nello script Python scelto
python -c "import re, pathlib; p = pathlib.Path('%SCRIPT_NAME%'); txt = p.read_text(encoding='utf-8'); target = r'%TARGET_DIR%'.replace('\\', '/'); txt = re.sub(r'(?im)^(\s*DRY_RUN\s*=\s*)(True|False)', r'\g<1>%DRY_VAL%', txt); txt = re.sub(r'(?im)^(\s*(?:DOWNLOADS_DIR|DOWNLOAD_PATH)\s*=\s*)(.+)$', lambda m: m.group(1) + (f'Path(r\"{target}\")' if 'Path' in m.group(2) else f'r\"{target}\"'), txt); p.write_text(txt, encoding='utf-8')"

if errorlevel 1 (
    echo [ERRORE] Impossibile aggiornare i parametri nello script. Verifica che Python sia nel PATH.
    pause
    exit /b
)

:: Esegue lo script Python
python "%SCRIPT_NAME%"

echo.
echo ========================================================
echo   OPERAZIONE TERMINATA
echo ========================================================
echo.
pause