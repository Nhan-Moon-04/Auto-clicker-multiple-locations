#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoClicker Test - Kiểm tra nhanh các thành phần
Chạy script này để đảm bảo mọi thứ hoạt động OK trước khi build exe
"""

import sys
import importlib

def test_imports():
    """Kiểm tra các thư viện cần thiết"""
    print("🧪 Kiểm tra các thư viện...")
    
    required_modules = [
        ('PyQt5.QtWidgets', 'PyQt5'),
        ('PyQt5.QtCore', 'PyQt5'),  
        ('PyQt5.QtGui', 'PyQt5'),
        ('pyautogui', 'pyautogui'),
        ('pynput', 'pynput'),
        ('json', 'json (built-in)'),
        ('threading', 'threading (built-in)'),
        ('random', 'random (built-in)'),
        ('time', 'time (built-in)')
    ]
    
    success_count = 0
    
    for module_name, display_name in required_modules:
        try:
            importlib.import_module(module_name)
            print(f"  ✅ {display_name}")
            success_count += 1
        except ImportError as e:
            print(f"  ❌ {display_name} - {e}")
    
    print(f"\n📊 Kết quả: {success_count}/{len(required_modules)} module OK")
    return success_count == len(required_modules)

def test_pyautogui():
    """Kiểm tra pyautogui cơ bản"""
    print("\n🖱️  Kiểm tra PyAutoGUI...")
    try:
        import pyautogui
        
        # Lấy kích thước màn hình
        screen_width, screen_height = pyautogui.size()
        print(f"  📺 Kích thước màn hình: {screen_width}x{screen_height}")
        
        # Lấy vị trí chuột hiện tại
        x, y = pyautogui.position()
        print(f"  🖱️  Vị trí chuột hiện tại: ({x}, {y})")
        
        print("  ✅ PyAutoGUI hoạt động OK")
        return True
        
    except Exception as e:
        print(f"  ❌ Lỗi PyAutoGUI: {e}")
        return False

def test_qt():
    """Kiểm tra PyQt5 cơ bản"""
    print("\n🖼️  Kiểm tra PyQt5...")
    try:
        from PyQt5 import QtWidgets, QtCore
        
        # Tạo QApplication test
        app = QtWidgets.QApplication([])
        
        print("  ✅ PyQt5 Application OK")
        print("  ✅ PyQt5 hoạt động OK")
        
        app.quit()
        return True
        
    except Exception as e:
        print(f"  ❌ Lỗi PyQt5: {e}")
        return False

def main():
    """Chạy tất cả tests"""
    print("=" * 60)
    print("🔍 AUTOCLICKER - TEST SYSTEM")
    print("   Kiểm tra hệ thống trước khi build exe")
    print("=" * 60)
    
    # Test 1: Import modules
    imports_ok = test_imports()
    
    # Test 2: PyAutoGUI
    pyautogui_ok = test_pyautogui()
    
    # Test 3: PyQt5
    qt_ok = test_qt()
    
    # Kết quả tổng
    print("\n" + "=" * 60)
    print("📋 TỔNG KẾT:")
    
    if imports_ok and pyautogui_ok and qt_ok:
        print("✅ TẤT CẢ TEST PASSED!")
        print("🚀 Có thể build exe an toàn")
        print("\n💡 Để build exe, chạy: build_exe_pro.bat")
    else:
        print("❌ CÓ LỖI XẢY RA!")
        print("🔧 Vui lòng cài đặt lại: pip install -r requirements.txt")
    
    print("=" * 60)
    input("\nNhấn Enter để thoát...")

if __name__ == "__main__":
    main()