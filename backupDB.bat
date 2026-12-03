@echo off
REM ================================
REM PostgreSQL Backup Script
REM ================================

REM ==== PostgreSQL bin directory ====
SET "PGBIN=C:\Program Files\PostgreSQL\18\bin"

REM ==== Database credentials ====
SET PGHOST=localhost
SET PGPORT=5432
SET PGUSER=postgres
SET PGPASSWORD=admin
SET DBNAME=myproject_db

REM ==== Backup directory ====
SET "BACKUP_DIR=C:\Users\ARB_Christian\Desktop\warranty_checker\backupDB"

REM ==== Create timestamp using PowerShell (safe format) ====
for /f %%i in ('powershell -command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set TIMESTAMP=%%i

REM ==== Create backup directory if it doesn't exist ====
if not exist "%BACKUP_DIR%" (
    mkdir "%BACKUP_DIR%"
)

REM ==== Backup file name ====
SET "BACKUP_FILE=%BACKUP_DIR%\%DBNAME%_%TIMESTAMP%.backup"

echo.
echo Starting backup...
echo Database: %DBNAME%
echo File: %BACKUP_FILE%
echo.

REM ==== Run backup ====
"%PGBIN%\pg_dump" -F c -b -v -f "%BACKUP_FILE%" %DBNAME%

REM ==== Check if backup succeeded ====
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ Backup FAILED!
    echo Please check your PostgreSQL connection and credentials.
) ELSE (
    echo.
    echo ✅ Backup completed successfully!
)

echo.
pause
