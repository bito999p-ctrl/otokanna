@echo off
chcp 65001 >nul
set PYTHONUTF8=1
set "TOOL=%~dp0otokanna.py"
if "%~1"=="" (
  echo Drop WAV files onto this file.
  pause
  exit /b 1
)
:next
if "%~1"=="" goto done
echo.
echo "%~nx1"
python "%TOOL%" "%~1" --more
shift
goto next
:done
echo.
pause
