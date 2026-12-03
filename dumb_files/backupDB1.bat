@echo off
REM ================================
REM PostgreSQL Backup Script
REM ================================

REM PostgreSQL bin directory
SET PGBIN="C:\Program Files\PostgreSQL\18\bin"

REM Database credentials
SET PGHOST=localhost
SET PGPORT=5432
SET PGUSER=postgres
SET PGPASSWORD=admin
SET DBNAME=myproject_db

REM Backup directory
SET BACKUP_DIR=C:\Users\ARB_Christian\Desktop\warranty_checker\backupDB

REM Create date format YYYY-MM-DD
SET DATE=%DATE:~10,4%-%DATE:~4,2%-%DATE:~7,2%

REM Create backup directory if not exists
if not exist %BACKUP_DIR% (
    mkdir %BACKUP_DIR%
)

REM Backup file name
SET BACKUP_FILE=%BACKUP_DIR%\%DBNAME%_%DATE%.backup

REM Run backup
%PGBIN%\pg_dump -F c -b -v -f "%BACKUP_FILE%" %DBNAME%

echo Backup completed successfully!
pause
