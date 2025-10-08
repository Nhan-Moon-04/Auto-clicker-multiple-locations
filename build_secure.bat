
@echo off
echo 🔨 Building AutoClicker Pro EXE (Secure)
echo ==========================================

echo 📋 Step 1: Clean old builds...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del *.spec 2>nul

echo 🗑️ Step 2: Remove development configs...
del autoclicker_config.json 2>nul
del *.pyc 2>nul
rmdir /s /q __pycache__ 2>nul

echo 📦 Step 3: Building EXE with PyInstaller...
pyinstaller --onefile --windowed --name "AutoClicker_Pro" ^
    --icon=icon.ico ^
    --add-data "README.md;." ^
    --exclude-module tkinter ^
    --exclude-module matplotlib ^
    --exclude-module numpy ^
    --exclude-module scipy ^
    autoclicker.py

echo ✅ Step 4: Build completed!
echo 📁 EXE location: dist\AutoClicker_Pro.exe

echo 🔐 Security Notes:
echo - Config file NOT included in EXE
echo - Each user will have separate license
echo - Keys are XOR encoded in source
echo - Multiple validation algorithms

pause
