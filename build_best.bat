@echo off
chcp 65001 >nul
color 0B
echo.
echo ██████╗ ██╗   ██╗██╗██╗     ██████╗     ███████╗██╗  ██╗███████╗
echo ██╔══██╗██║   ██║██║██║     ██╔══██╗    ██╔════╝╚██╗██╔╝██╔════╝
echo ██████╔╝██║   ██║██║██║     ██║  ██║    █████╗   ╚███╔╝ █████╗  
echo ██╔══██╗██║   ██║██║██║     ██║  ██║    ██╔══╝   ██╔██╗ ██╔══╝  
echo ██████╔╝╚██████╔╝██║███████╗██████╔╝    ███████╗██╔╝ ██╗███████╗
echo ╚═════╝  ╚═════╝ ╚═╝╚══════╝╚═════╝     ╚══════╝╚═╝  ╚═╝╚══════╝
echo.
echo                🎯 AutoClicker Pro - Fixed Version
echo                   ⭐ Phiên bản tối ưu nhất ⭐
echo.
echo ================================================================

echo 🔍 [1/4] Kiểm tra Python...
python --version 2>nul
if errorlevel 1 (
    echo ❌ Python không được cài đặt!
    echo 🔗 Tải tại: https://python.org
    pause
    exit /b 1
)
echo ✅ Python đã sẵn sàng

echo.
echo 📦 [2/4] Cài đặt PyInstaller...
pip install pyinstaller --quiet --disable-pip-version-check
if errorlevel 1 (
    echo ❌ Không thể cài PyInstaller!
    pause
    exit /b 1
)
echo ✅ PyInstaller đã sẵn sàng

echo.
echo 🔨 [3/4] Build AutoClicker Pro Fixed...
echo 💡 Đang tạo file exe từ autoclicker_fixed.py...

pyinstaller --onefile --windowed --name "AutoClickerPro-Fixed" --distpath "./dist" autoclicker_fixed.py --hidden-import PyQt5.sip

if errorlevel 1 (
    echo ❌ Build thất bại!
    echo 🔧 Thử build phiên bản khác...
    echo.
    echo 🔄 Build autoclicker_mobile.py...
    pyinstaller --onefile --windowed --name "AutoClickerPro-Mobile" --distpath "./dist" autoclicker_mobile.py --hidden-import PyQt5.sip
    
    if errorlevel 1 (
        echo ❌ Tất cả phiên bản đều build thất bại!
        pause
        exit /b 1
    )
    
    echo ✅ Build Mobile version thành công!
    goto success_mobile
)

echo ✅ Build Fixed version thành công!

echo.
echo 🎉 [4/4] Hoàn thành!

echo.
echo ================================================================
echo ✅ BUILD THÀNH CÔNG!
echo.
echo 📁 File exe được tạo tại:
dir .\dist\AutoClickerPro-Fixed.exe 2>nul
if errorlevel 1 (
    echo    ❌ Không tìm thấy AutoClickerPro-Fixed.exe
) else (
    echo    📂 .\dist\AutoClickerPro-Fixed.exe
)

echo.
echo 🎯 Tính năng chính:
echo    ✅ Chọn vùng hoạt động PERFECT
echo    ✅ Ẩn app khi chọn vùng  
echo    ✅ Click ngẫu nhiên tránh phát hiện
echo    ✅ Thời gian random không pattern
echo    ✅ Multi-step auto loop
echo    ✅ Hotkey F8 tiện lợi
echo.
goto end

:success_mobile
echo.
echo ================================================================
echo ✅ BUILD MOBILE VERSION THÀNH CÔNG!
echo.
echo 📁 File exe được tạo tại:
dir .\dist\AutoClickerPro-Mobile.exe 2>nul
echo.
echo 📱 Phiên bản Mobile Style với giao diện compact
echo.

:end
echo ================================================================
echo 🚀 SẴN SÀNG SỬ DỤNG!
echo.
echo 💡 Copy file exe sang máy khác không cần cài Python
echo 🎓 Hoàn hảo cho báo cáo đồ án môn học
echo.
echo ================================================================
echo 📚 CHỈ SỬ DỤNG CHO MỤC ĐÍCH HỌC TẬP!
echo ⚖️  TUÂN THỦ PHÁP LUẬT VÀ ĐIỀU KHOẢN SỬ DỤNG
echo ================================================================
echo.
pause