@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0.." || exit /b 1

if not exist "dist\MarkdownPDF.exe" goto need_build
if not exist ".venv\Scripts\python.exe" goto need_build

".venv\Scripts\python.exe" -B "scripts\package_zip.py"
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%

:need_build
echo Run scripts\build.bat before packaging. 1>&2
popd
exit /b 1
