@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0.." || exit /b 1

set "PYTHON=.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
    echo Creating .venv...
    where py >nul 2>&1
    if errorlevel 1 (
        call python -m venv .venv
    ) else (
        py -3 -m venv .venv
    )
    if errorlevel 1 goto failed
)

"%PYTHON%" -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3, 12) else 'Python 3.12 or later is required.')"
if errorlevel 1 goto failed

echo Installing build dependencies...
"%PYTHON%" -m pip install --disable-pip-version-check -r requirements-build.txt
if errorlevel 1 goto failed

echo Building MarkdownPDF.exe...
"%PYTHON%" -m PyInstaller --noconfirm "build-config\Markdown-PDF.spec"
if errorlevel 1 goto failed
if not exist "dist\MarkdownPDF.exe" goto failed

echo Built "%CD%\dist\MarkdownPDF.exe"
popd
exit /b 0

:failed
echo Build failed. 1>&2
popd
exit /b 1
