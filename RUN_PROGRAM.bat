@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PROGRAM=%~dp005 Source Code\interface\interactive_menu.py"
if not exist "%PROGRAM%" set "PROGRAM=%~dp0Source_Code\interface\interactive_menu.py"
if not exist "%PROGRAM%" goto missing_program

py -3 -B -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 goto run_py
python -B -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 goto run_python

echo Python 3.10 atau lebih baru belum tersedia.
echo Pasang Python dari https://www.python.org/downloads/windows/
echo Centang "Add Python to PATH" ketika memasang.
echo Setelah selesai, buka kembali RUN_PROGRAM.bat.
pause
exit /b 1

:run_py
py -3 -B -X utf8 "%PROGRAM%"
goto check_result

:run_python
python -B -X utf8 "%PROGRAM%"

:check_result
set "PROGRAM_STATUS=%ERRORLEVEL%"
if "%PROGRAM_STATUS%"=="0" exit /b 0
echo Program berhenti dengan galat ^(kode %PROGRAM_STATUS%^).
pause
exit /b %PROGRAM_STATUS%

:missing_program
echo Berkas menu tidak ditemukan.
echo Ekstrak seluruh paket dan jalankan RUN_PROGRAM.bat dari folder proyek.
pause
exit /b 1

