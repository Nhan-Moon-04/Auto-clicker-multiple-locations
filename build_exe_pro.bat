@echo off
chcp 65001 >nul
color 0A
echo.
echo ██████╗ ██╗   ██╗██╗██╗     ██████╗     ███████╗██╗  ██╗███████╗
echo ██╔══██╗██║   ██║██║██║     ██╔══██╗    ██╔════╝╚██╗██╔╝██╔════╝
echo ██████╔╝██║   ██║██║██║     ██║  ██║    █████╗   ╚███╔╝ █████╗  
echo ██╔══██╗██║   ██║██║██║     ██║  ██║    ██╔══╝   ██╔██╗ ██╔══╝  
echo ██████╔╝╚██████╔╝██║███████╗██████╔╝    ███████╗██╔╝ ██╗███████╗
echo ╚═════╝  ╚═════╝ ╚═╝╚══════╝╚═════╝     ╚══════╝╚═╝  ╚═╝╚══════╝
echo.
echo                    AutoClicker Pro Builder
echo                   For Educational Purpose Only
echo.
echo ================================================================

echo [1/3] Kiểm tra môi trường...
python --version
if errorlevel 1 (
    echo ❌ Python không được cài đặt!
    echo Vui lòng cài Python từ https://python.org
    pause
    exit /b 1
)
echo ✅ Python OK

echo.
echo [2/3] Cài đặt PyInstaller...
pip install pyinstaller
if errorlevel 1 (
    echo ❌ Không thể cài PyInstaller!
    pause
    exit /b 1
)
echo ✅ PyInstaller OK

echo.
echo [3/3] Build file EXE...
echo 🔨 Đang build AutoClicker.exe...

pyinstaller --onefile --windowed --name "AutoClicker" --distpath "./dist" autoclicker.py

if errorlevel 1 (
    echo ❌ Build thất bại!
    echo Vui lòng kiểm tra lỗi phía trên
    pause
    exit /b 1
)

echo.
echo ================================================================
echo ✅ BUILD THÀNH CÔNG!
echo.
echo 📁 File exe được tạo tại: .\dist\AutoClicker.exe
echo 📏 Kích thước: 
dir .\dist\AutoClicker.exe
echo.
echo 🚀 Có thể copy file exe này sang máy khác để chạy
echo 💡 Không cần cài Python trên máy đích
echo.
echo ================================================================
echo 📚 CHỈ SỬ DỤNG CHO MỤC ĐÍCH HỌC TẬP!
echo ⚖️  TUÂN THỦ PHÁP LUẬT VÀ ĐIỀU KHOẢN SỬ DỤNG
echo ================================================================
echo.
pause