@echo off
echo ================================
echo   AutoClicker - Build to EXE
echo ================================
echo.

echo Installing required packages...
pip install pyinstaller

echo.
echo Building executable...
pyinstaller --onefile --windowed --name "AutoClicker" autoclicker.py

echo.
echo ================================
echo Build completed!
echo Check the 'dist' folder for AutoClicker.exe
echo ================================
pause