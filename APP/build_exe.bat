@echo off
chcp 65001 >nul
echo ========================================
echo    Compilation StabMarket pour Windows
echo ========================================
echo.

echo [1/6] Nettoyage des anciens builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [2/6] Verification des imports PyQt6...
findstr /s /i "PyQt6" *.py >nul 2>&1
if %errorlevel% equ 0 (
    echo ERREUR : Des imports PyQt6 sont encore presents !
    echo Fichiers concernes :
    findstr /s /i "PyQt6" *.py
    echo.
    echo Veuillez remplacer PyQt6 par PySide6 dans ces fichiers.
    pause
    exit /b 1
) else (
    echo OK : Aucun import PyQt6 detecte.
)

echo [3/6] Installation des dependances...
pip install pyinstaller PySide6 pandas openpyxl

echo [4/6] Creation du fichier __init__.py...
if not exist test_app\__init__.py (
    type nul > test_app\__init__.py
    echo Fichier __init__.py cree
)

echo [5/6] Compilation avec PyInstaller...
pyinstaller --clean --noconfirm caisse.spec

if %errorlevel% neq 0 (
    echo.
    echo ERREUR lors de la compilation !
    pause
    exit /b 1
)

echo [6/6] Verification finale...
if exist "dist\StabMarket.exe" (
    echo.
    echo ========================================
    echo    COMPILATION REUSSIE !
    echo ========================================
    echo.
    echo Votre executable : dist\StabMarket.exe
) else (
    echo ERREUR : L'executable n'a pas ete cree !
)

echo.
pause >nul