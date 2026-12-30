@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0.." || exit /b 1

set "PYTHON=.venv\Scripts\python.exe"
if exist "%PYTHON%" goto check_venv

set "LAUNCHER=python"
where py >nul 2>&1 && set "LAUNCHER=py -3"
call %LAUNCHER% -I scripts\check_build_python.py --bootstrap
if errorlevel 1 goto failed
echo Creating .venv...
call %LAUNCHER% -m venv .venv
if errorlevel 1 goto failed

:check_venv
"%PYTHON%" -I scripts\check_build_python.py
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
