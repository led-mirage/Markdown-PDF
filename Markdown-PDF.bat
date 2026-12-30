@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "VENV=%~dp0.venv"
set "PYTHON=%VENV%\Scripts\python.exe"
if not exist "%PYTHON%" (
    py -3 -I -m venv "%VENV%"
    if errorlevel 1 goto failed
)
"%PYTHON%" -I -c "import markdown_it, playwright.sync_api" >nul 2>&1
if errorlevel 1 (
    "%PYTHON%" -I -m pip install -r "%~dp0requirements.txt"
    if errorlevel 1 goto failed
)
"%PYTHON%" -B "%~dp0src\md_to_pdf.py" %*
if not errorlevel 1 exit /b 0
:failed
pause
exit /b 1
