# 🎯 AutoClicker Pro - Hướng dẫn đầy đủ

## 📋 Tổng quan

AutoClicker Pro là ứng dụng tự động click chuột với các tính năng thông minh để tránh phát hiện:

### ✨ Tính năng chính:

- 🎯 **Vùng click thông minh**: Thay vì click cố định 1 điểm, click ngẫu nhiên trong vùng
- ⏱️ **Thời gian linh hoạt**: Delay cố định + random thêm để tránh phát hiện
- 🔄 **Multi-step**: Có thể tạo nhiều bước, tự động chuyển đổi
- 🔁 **Loop tự động**: Lặp lại vô hạn hoặc số lần nhất định
- ⌨️ **Hotkey F8**: Start/Stop nhanh chóng
- 💾 **Lưu/Load**: Lưu cấu hình để sử dụng lại
- 🖱️ **Drag & Drop**: Chọn vùng bằng cách kéo thả

## 🚀 Cách sử dụng

### Bước 1: Thêm Step đầu tiên

1. Click **"Add Step"**
2. Nhập tên cho step (VD: "Click Menu")
3. Click **"Drag to select region"**
4. Kéo chọn vùng trên màn hình mà bạn muốn click
5. Cấu hình thời gian:
   - **Base delay**: Thời gian cố định (VD: 3 giây)
   - **Random min/max**: Thời gian random thêm (VD: 1-3 giây)
6. Click **OK**

### Bước 2: Thêm các Step tiếp theo

- Click **"Add Step"** để thêm Step 2, 3, 4, 5...
- Mỗi step sẽ có vùng và thời gian riêng
- App sẽ chạy theo thứ tự: Step 1 → Step 2 → Step 3... → quay lại Step 1

### Bước 3: Chạy AutoClick

1. Tick ✅ **"Loop"** nếu muốn lặp vô hạn
2. Click **"Start"** hoặc nhấn **F8**
3. App sẽ:
   - Click ngẫu nhiên trong vùng Step 1
   - Đợi 3s + random(1-3s) = 4-6s
   - Click ngẫu nhiên trong vùng Step 2
   - Tiếp tục...

### Bước 4: Dừng

- Click **"Stop"** hoặc nhấn **F8**
- Hoặc di chuyển chuột vào góc màn hình (failsafe)

## 🛠️ Build thành file EXE

### Cách 1: Sử dụng script tự động

```bash
# Chạy file batch
./build_exe.bat
```

### Cách 2: Manual

```bash
# Cài PyInstaller
pip install pyinstaller

# Build exe
pyinstaller --onefile --windowed --name "AutoClicker" autoclicker.py

# File exe sẽ ở trong folder dist/
```

### Cách 3: Advanced build

```bash
# Build với icon và các tùy chọn khác
pyinstaller --onefile --windowed --icon=icon.ico --name "AutoClickerPro" autoclicker.py
```

## 💡 Ví dụ thực tế

### Trường hợp: Auto click game/app

1. **Step 1**: Click vùng "Play button" (3s + random 1-2s)
2. **Step 2**: Click vùng "Collect reward" (5s + random 2-3s)
3. **Step 3**: Click vùng "Next level" (2s + random 1-4s)
4. **Step 4**: Click vùng "Menu" (1s + random 0.5-1.5s)
5. Loop: Quay lại Step 1

### Lợi ích:

- ✅ Click ngẫu nhiên trong vùng → Khó phát hiện hơn
- ✅ Thời gian random → Không có pattern cố định
- ✅ Nhiều step → Tự động hóa cả quy trình
- ✅ Hotkey F8 → Dừng khẩn cấp dễ dàng

## ⚠️ Lưu ý quan trọng

- 📚 **CHỈ SỬ DỤNG CHO MỤC ĐÍCH HỌC TẬP**
- ⚖️ Tuân thủ điều khoản sử dụng của app/game
- 🚫 Không vi phạm pháp luật
- 🛡️ Sử dụng có trách nhiệm

## 🔧 Troubleshooting

### Lỗi không chạy được:

```bash
# Cài lại dependencies
pip install --upgrade -r requirements.txt
```

### Lỗi build exe:

```bash
# Thử cách khác
pip install auto-py-to-exe
auto-py-to-exe
```

### Lỗi click không chính xác:

- Kiểm tra lại vùng đã chọn
- Đảm bảo vùng không quá nhỏ
- Thử chạy với quyền Administrator

## 📁 Cấu trúc project

```
AutoClicker/
├── autoclicker.py        # Main app
├── requirements.txt      # Dependencies
├── build_exe.bat        # Auto build script
├── setup.py             # cx_Freeze config
├── README.md            # This file
└── config_autoclicker.json  # Auto-generated config
```

## 🎓 Học thêm

- Python GUI với PyQt5
- Automation với pyautogui
- Package Python app thành exe
- Mouse/keyboard handling

**Happy coding! 🚀**
