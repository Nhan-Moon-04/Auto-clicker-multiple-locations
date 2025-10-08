@echo off
echo 🔨 Building AutoClicker Pro EXE (Minimal Size)
echo ============================================

echo 📋 Step 1: Clean old builds...
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del *.spec 2>nul

echo 🗑️ Step 2: Remove development configs...
del autoclicker_config.json 2>nul
del *.pyc 2>nul
rmdir /s /q __pycache__ 2>nul

echo 📦 Step 3: Building MINIMAL EXE...
pyinstaller --onefile --windowed --name "AutoClicker_Pro" ^
    --icon=icon.ico ^
    --exclude-module tkinter ^
    --exclude-module matplotlib ^
    --exclude-module numpy ^
    --exclude-module scipy ^
    --exclude-module pandas ^
    --exclude-module PIL.ImageTk ^
    --exclude-module PIL.ImageDraw ^
    --exclude-module PIL.ImageFont ^
    --exclude-module cv2.dnn ^
    --exclude-module cv2.ml ^
    --exclude-module cv2.objdetect ^
    --exclude-module cv2.face ^
    --exclude-module cv2.photo ^
    --exclude-module cv2.video ^
    --exclude-module cv2.videoio ^
    --exclude-module PyQt5.QtNetwork ^
    --exclude-module PyQt5.QtSql ^
    --exclude-module PyQt5.QtWebKit ^
    --exclude-module PyQt5.QtXml ^
    --exclude-module PyQt5.QtTest ^
    --exclude-module PyQt5.QtMultimedia ^
    --strip ^
    --noupx ^
    autoclicker.py

echo ✅ Step 4: Build completed!
echo 📁 EXE location: dist\AutoClicker_Pro.exe

echo 🔧 Size Optimization Applied:
echo - Excluded unused GUI modules
echo - Stripped debug symbols
echo - Excluded OpenCV advanced features
echo - Excluded PyQt5 network/web modules

pause