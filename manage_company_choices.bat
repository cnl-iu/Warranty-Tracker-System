@echo off
REM ============================================================================
REM COMPANY_CHOICES Management Utility
REM Purpose: Manage COMPANY_CHOICES across Item, ServiceRepair, RMA, and TradeIn
REM ============================================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

:MENU
cls
echo.
echo ============================================================================
echo                    COMPANY_CHOICES Management Utility
echo ============================================================================
echo.
echo Current Status:
echo   - Item.COMPANY_CHOICES (Line 25)
echo   - ServiceRepair.COMPANY_CHOICES (Line 279)
echo   - RMA.COMPANY_CHOICES (Line 503)
echo   - TradeIn.COMPANY_CHOICES (Needs verification)
echo.
echo ============================================================================
echo Options:
echo.
echo   1. Extract COMPANY_CHOICES to choices.py (DRY principle)
echo   2. Count duplicates of COMPANY_CHOICES in models.py
echo   3. View COMPANY_CHOICES definition (Item model)
echo   4. Update all models to use shared choices.py
echo   5. Verify all models use same COMPANY_CHOICES
echo   6. Backup current models.py
echo   7. Exit
echo.
echo ============================================================================
echo.

set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto EXTRACT
if "%choice%"=="2" goto COUNT
if "%choice%"=="3" goto VIEW
if "%choice%"=="4" goto UPDATE
if "%choice%"=="5" goto VERIFY
if "%choice%"=="6" goto BACKUP
if "%choice%"=="7" goto EXIT
echo Invalid choice. Please try again.
timeout /t 2 >nul
goto MENU

:EXTRACT
cls
echo.
echo ============================================================================
echo                    Extracting COMPANY_CHOICES
echo ============================================================================
echo.
echo This will create a new file: inventory/choices.py
echo.
if not exist "inventory\choices.py" (
    echo Creating inventory/choices.py...
    (
        echo # Auto-generated choices file
        echo # Source: models.py - COMPANY_CHOICES
        echo # Last updated: %date% %time%
        echo.
        echo COMPANY_CHOICES = [
        echo     ('2GO Group Inc','2GO Group Inc'),
        echo     ('A.C Garcia Palm Oil Mill Corp.','A.C Garcia Palm Oil Mill Corp.'),
        echo     ('ADELLE GRACE','ADELLE GRACE'),
        echo     ('AGRI-BIO Philippines', 'AGRI-BIO Philippines'),
        echo     ('AIM Global','AIM Global'),
        echo     ('Alliance in Motion Global','Alliance in Motion Global'),
        echo     ('AMWSLAI', 'AMWSLAI'),
        echo     ('ARB Demo Unit','ARB Demo Unit'),
        echo     ('ARB Logography', 'ARB Logography'),
        echo     ('ARB Technical Asset', 'ARB Technical Asset'),
        echo     ('Bacoor','Bacoor'),
        echo     ('Benzar','Benzar'),
        echo     ('Brgy. Norte Ugong', 'Brgy. Norte Ugong'),
        echo     ('CABARRUS','CABARRUS'),
        echo     ('Career Express','Career Express'),
        echo     ('Cavite State University','Cavite State University'),
        echo     ('COAST GUARD','COAST GUARD'),
        echo     ('CRISTORA','CRISTORA'),
        echo     ('DAR AL ULOOM','DAR AL ULOOM'),
        echo     ('DIGIFLASH','DIGIFLASH'),
        echo     ('Diversify (HGS)','Diversify (HGS)'),
        echo     ('Doris General Merch.','Doris General Merch.'),
        echo     ('Dynacrest','Dynacrest'),
        echo     ('Easytrip', 'Easytrip'),
        echo     ('ELID','ELID'),
        echo     ('EMS','EMS'),
        echo     ('Enshored-Cebu','Enshored-Cebu'),
        echo     ('Enshored-Manila','Enshored-Manila'),
        echo     ('EPSON','EPSON'),
        echo     ('ETIQA','ETIQA'),
        echo     ('GEMS Training','GEMS Training'),
        echo     ('Gil Lirios','Gil Lirios'),
        echo     ('Global Mode Manpower Services','Global Mode Manpower Services'),
        echo     ('Guang Ming','Guang Ming'),
        echo     ('Holland Park Condominium Corp.','Holland Park Condominium Corp.'),
        echo     ('IDSMED','IDSMED'),
        echo     ('ISU-CABAGAN','ISU-CABAGAN'),
        echo     ('ISS Facility Services Phils Inc.','ISS Facility Services Phils Inc.'),
        echo     ('ITBS','ITBS'),
        echo     ('JVC Security','JVC Security'),
        echo     ('Kito-Kiko','Kito-Kiko'),
        echo     ('Lead Educational','Lead Educational'),
        echo     ('LGU Cainta', 'LGU Cainta'),
        echo     ('Lyceum Laguna','Lyceum Laguna'),
        echo     ('Magni-Point Enterprise','Magni-Point Enterprise'),
        echo     ('Maren Banaag','Maren Banaag'),
        echo     ('Masbate Colleges','Masbate Colleges'),
        echo     ('Mayor AL','Mayor AL'),
        echo     ('MESCO','MESCO'),
        echo     ('MESLA','MESLA'),
        echo     ('Metro Shoppers','Metro Shoppers'),
        echo     ('Municipal Of CABAGAN Isabela','Municipal Of CABAGAN Isabela'),
        echo     ('Municipality of Tanza','Municipality of Tanza'),
        echo     ('ORBIX','ORBIX'),
        echo     ('PAFCPIC','PAFCPIC'),
        echo     ('PANRAMA','PANRAMA'),
        echo     ('PCII-PCC','PCII-PCC'),
        echo     ('Private Corporation', 'Private Corporation'),
        echo     ('Provincial Government of Isabela (Capitol)', 'Provincial Government of Isabela (Capitol)'),
        echo     ('PTCII','PTCII'),
        echo     ('SCMC', 'SCMC'),
        echo     ('SELEGNA','SELEGNA'),
        echo     ('SMDC','SMDC'),
        echo     ('Squidpay','Squidpay'),
        echo     ('Sta. Clara','Sta. Clara'),
        echo     ('TGP Pharma','TGP Pharma'),
        echo     ('TIVOLI','TIVOLI'),
        echo     ('Torres Technology','Torres Technology'),
        echo     ('USPF','USPF'),
        echo     ('Victory 77','Victory 77'),
        echo     ('PUEBLO','PUEBLO'),
        echo     ('LASAC','LASAC'),
        echo     ('MFR','MFR'),
        echo     ('ORVIXS','ORVIXS'),
        echo     ('All Cards','All Cards'),
        echo     ('DMCI','DMCI'),
        echo     ('Servant','Servant'),
        echo     ('Angles Beach Club Resort Corp.','Angles Beach Club Resort Corp.'),
        echo     ('CJ Clemente','CJ Clemente'),
        echo     ("Army's Angel","Army's Angel"),
        echo     ('Connell Bros','Connell Bros'),
        echo     ('CAAP','CAAP'),
        echo     ('Flor Ragua/Francis Ragua','Flor Ragua/Francis Ragua'),
        echo     ('Stellar Expedient Manpower DevT. Corp.','Stellar Expedient Manpower DevT. Corp.'),
        echo     ('DIFF SIGMA','DIFF SIGMA'),
        echo     ('Genesis','Genesis'),
        echo     ('Mount Carmel','Mount Carmel'),
        echo     ('Monlimar','Monlimar'),
        echo     ('Getwell Health System','Getwell Health System'),
        echo     ('Bayan ng Binangonan','Bayan ng Binangonan'),
        echo     ('ICAM','ICAM'),
        echo     ('ABC Hotel','ABC Hotel'),
        echo     ('Slimmers World','Slimmers World'),
        echo     ('St. Michael Institute','St. Michael Institute'),
        echo     ('UPHR Molino','UPHR Molino'),
        echo     ('Watsons','Watsons'),
        echo     ('Singapore School Manila','Singapore School Manila'),
        echo     ('Singapore School Clark','Singapore School Clark'),
        echo     ('Almer Corporation','Almer Corporation'),
        echo     ('Mother Perpetua Parochial School','Mother Perpetua Parochial School'),
        echo     ('Lipa City Colleges','Lipa City Colleges'),
        echo     ('Others','Others'),
        echo ]
    ) > "inventory\choices.py"
    echo.
    echo [SUCCESS] inventory/choices.py created!
    echo.
    echo Next steps:
    echo   1. Review inventory/choices.py
    echo   2. Update models.py imports: from .choices import COMPANY_CHOICES
    echo   3. Remove duplicate COMPANY_CHOICES definitions from each model
    echo.
) else (
    echo [INFO] inventory/choices.py already exists!
)
pause
goto MENU

:COUNT
cls
echo.
echo ============================================================================
echo                    Counting COMPANY_CHOICES Duplicates
echo ============================================================================
echo.
for /f %%A in ('findstr /c:"COMPANY_CHOICES = [" inventory\models.py ^| find /c /v ""') do set count=%%A
echo Total COMPANY_CHOICES definitions found: !count!
echo.
echo Locations:
findstr /n "COMPANY_CHOICES = \[" inventory\models.py
echo.
pause
goto MENU

:VIEW
cls
echo.
echo ============================================================================
echo                    COMPANY_CHOICES Preview (First 20 items)
echo ============================================================================
echo.
findstr /n "('.*','.*')" inventory\models.py | more
echo.
pause
goto MENU

:UPDATE
cls
echo.
echo ============================================================================
echo                    Update Models to Use Shared choices.py
echo ============================================================================
echo.
echo This option requires manual updates to models.py:
echo.
echo 1. Add at top of models.py:
echo    from .choices import COMPANY_CHOICES
echo.
echo 2. Remove the COMPANY_CHOICES = [ ... ] definition from:
echo    - Item class
echo    - ServiceRepair class
echo    - RMA class
echo    - TradeIn class
echo.
echo 3. Keep the line: company = models.CharField(..., choices=COMPANY_CHOICES, ...)
echo.
echo Note: Use VS Code Find & Replace for efficient updates
echo       Press Ctrl+H in VS Code
echo.
pause
goto MENU

:VERIFY
cls
echo.
echo ============================================================================
echo                    Verification Report
echo ============================================================================
echo.
echo Checking COMPANY_CHOICES consistency...
echo.
findstr /n "COMPANY_CHOICES = \[" inventory\models.py
echo.
echo Checking company field definitions...
echo.
findstr /n "company = models.CharField.*COMPANY_CHOICES" inventory\models.py
echo.
pause
goto MENU

:BACKUP
cls
echo.
echo ============================================================================
echo                    Backup Current models.py
echo ============================================================================
echo.
if not exist "backupDB" mkdir backupDB
set timestamp=%date:~-4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set timestamp=%timestamp: =0%
copy inventory\models.py "backupDB\models_backup_%timestamp%.py"
echo.
echo [SUCCESS] Backup created: backupDB\models_backup_%timestamp%.py
echo.
pause
goto MENU

:EXIT
cls
echo.
echo Thank you for using COMPANY_CHOICES Management Utility!
echo.
exit /b 0
