@echo off
title Quantum File Encryptor

REM Handle UNC paths (WSL, network drives, etc.)
pushd "%~dp0"
if errorlevel 1 (
    echo [!] Cannot access folder. Copying to temp...
    xcopy /E /I /Y "%~dp0" "%TEMP%\QuantumEncryptor" >nul
    cd /d "%TEMP%\QuantumEncryptor"
)

REM Read version from setup.iss
set VERSION=Unknown
for /f "tokens=2 delims==" %%a in ('findstr /C:"MyAppVersion" setup.iss 2^>nul') do (
    set VERSION=%%a
)
set VERSION=%VERSION:"=%

echo.
echo ================================================================
echo   Quantum File Encryptor  v%VERSION%
echo ================================================================
echo   Post-Quantum Hybrid Encryption
echo   FIPS 203 ML-KEM-1024 + AES-256-GCM
echo ================================================================
echo.

REM IMPORTANT: Use py -3.14 (NOT -3.14t which is freethreaded and causes GIL errors)
py -3.14 encryptor_console.py

if errorlevel 1 (
    echo.
    echo [ERROR] Python not found or script failed.
    echo If you see a GIL error, you may need to install Python 3.12 LTS.
    echo Your Python 3.14t (freethreaded) has compatibility issues.
)

popd
pause
