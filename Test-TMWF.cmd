@echo off
setlocal
cd /d "%~dp0" || exit /b 2
if /i "%~1"=="setup" goto setup
if not exist ".venv\Scripts\python.exe" (
  echo First review requirements-hermes.txt and run Test-TMWF.cmd setup
  exit /b 2
)
if /i "%~1"=="offline" goto offline
if /i "%~1"=="smoke" goto smoke
echo Usage: Test-TMWF.cmd setup ^| offline ^| smoke ["Steam common directory"]
exit /b 2

:setup
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv || exit /b 2
)
".venv\Scripts\python.exe" -m pip install -r requirements-hermes.txt || exit /b 2
:offline
".venv\Scripts\python.exe" -m tmwf_cycle smoke
exit /b %errorlevel%

:smoke
set "COMMON=%ProgramFiles(x86)%\Steam\steamapps\common"
if not "%~2"=="" set "COMMON=%~2"
".venv\Scripts\python.exe" -m tmwf_cycle smoke --steam-common "%COMMON%"
exit /b %errorlevel%
