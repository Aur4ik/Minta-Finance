@echo off
chcp 65001 >nul
cd /d "%~dp0"

if exist .venv\Scripts\python.exe goto have_venv

set "SYS_PY="
where py >nul 2>nul && set "SYS_PY=py -3"
if not defined SYS_PY where python >nul 2>nul && set "SYS_PY=python"
if not defined SYS_PY (
  echo Python не найден. Установите Python 3.12 или новее с python.org
  echo и отметьте галочку "Add python.exe to PATH".
  goto fail
)
echo Создаю окружение .venv ...
%SYS_PY% -m venv .venv
if errorlevel 1 goto fail

:have_venv
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import django" >nul 2>nul
if errorlevel 1 (
  echo Устанавливаю зависимости ...
  "%PY%" -m pip install -r requirements.txt
  if errorlevel 1 goto fail
)

"%PY%" local.py
if errorlevel 1 goto fail
goto end

:fail
echo.
echo Запуск не удался - см. сообщение выше.
:end
pause
