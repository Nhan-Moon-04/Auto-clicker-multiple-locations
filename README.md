# 🎯 AutoClicker Pro - Dự án học tập

## � Hệ thống License

**AutoClicker Pro** sử dụng mô hình **FREEMIUM** giống Laragon:

### 🆓 **Phiên bản MIỄN PHÍ**

- ✅ **Đầy đủ tính năng** - Không giới hạn chức năng
- ✅ Sử dụng vĩnh viễn hoàn toàn FREE
- 📢 Popup quảng cáo xuất hiện **mỗi 5 phút** (có thể bỏ qua)

### 💎 **Phiên bản PRO (License)**

- 🚫 **Tắt popup quảng cáo vĩnh viễn**
- ⚡ Hỗ trợ ưu tiên 24/7
- 💝 Ủng hộ developer phát triển tiếp

### 📞 **Mua License**

- **WhatsApp: 0989057191**
- **Giá**: Chỉ từ 50.000đ
- **Thanh toán**: Chuyển khoản, ví điện tử

## �📱 Các phiên bản có sẵn

### 1. **autoclicker_fixed.py** - ⭐ KHUYẾN NGHỊ

- ✅ **Chọn vùng hoạt động PERFECT** - Ẩn app hoàn toàn khi chọn vùng
- ✅ Giao diện đẹp, chuyên nghiệp
- ✅ Chức năng đầy đủ và ổn định
- ✅ Phù hợp để nộp đồ án

### 2. **autoclicker_mobile.py** - 📱 Style Mobile

- ✅ Giao diện giống app điện thoại
- ✅ Compact và dễ sử dụng
- ✅ Phù hợp cho demo nhanh

### 3. **autoclicker_improved.py** - 🔧 Phiên bản nâng cao

- ✅ Nhiều tính năng advanced
- ✅ Table view chi tiết
- ✅ Phù hợp cho người dùng power

### 4. **autoclicker.py** - 📋 Phiên bản gốc

- ✅ Stable, đã test kỹ
- ✅ Code sạch, dễ hiểu

## 🎯 Tính năng chính

### ⭐ **Chọn vùng thông minh**

- 🎯 Chọn vùng thay vì điểm cố định (giống chụp ảnh màn hình)
- 🎲 Click ngẫu nhiên trong vùng để **TRÁNH PHÁT HIỆN**
- 📱 Ẩn app hoàn toàn khi chọn vùng

### ⏰ **Thời gian linh hoạt**

- ⏱️ Thời gian cố định + Random thêm
- 🎲 VD: 2s + random(0-1s) = 2.0s đến 3.0s
- 🤖 Không có pattern cố định → Tránh phát hiện

### 🔄 **Multi-step Auto**

- 📝 Tạo nhiều bước (Bước 1 → 2 → 3 → 4 → 5...)
- 🔄 Tự động loop quay về bước đầu
- ✅ Enable/Disable từng bước riêng biệt

## 🚀 Cách sử dụng nhanh

### 1️⃣ Chạy app (KHUYÊN DÙNG):

```bash
python autoclicker_fixed.py
```

### 2️⃣ Hoặc chạy phiên bản khác:

```bash
python autoclicker_mobile.py    # Style mobile
python autoclicker_improved.py  # Nhiều tính năng
python autoclicker.py           # Phiên bản gốc
```

## 🎮 Hướng dẫn sử dụng

### Bước 1: Thêm vùng click

1. Click **"➕ Thêm vùng"**
2. Nhập tên (VD: "Click nút Play")
3. Click **"📸 Chọn vùng trên màn hình"**
4. **App sẽ ẩn hoàn toàn** → Kéo chọn vùng như chụp ảnh
5. Cấu hình thời gian chờ
6. Click **OK**

### Bước 2: Chạy Auto Click

1. ✅ Tick các vùng muốn sử dụng
2. ✅ Tick **"🔄 Lặp lại vô hạn"** nếu cần
3. Click **"▶️ BẮT ĐẦU"** hoặc nhấn **F8**

### Bước 3: Dừng

- Nhấn **F8** hoặc click **"⏹️ DỪNG"**
- **Di chuột vào góc màn hình** (khẩn cấp)

## Hướng dẫn sử dụng

### 1. Thêm bước mới

- Click "Add Step"
- Nhập tên cho bước
- Click "Drag to select region" và kéo chọn vùng trên màn hình
- Nhập thời gian delay cố định (giây)
- Nhập thời gian random thêm min/max (giây)

### 2. Chạy autoclicker

- Tick "Loop" nếu muốn lặp lại vô hạn
- Click "Start" hoặc nhấn F8
- Để dừng: Click "Stop" hoặc nhấn F8, hoặc di chuyển chuột vào góc màn hình

### 3. Lưu/Load cấu hình

- "Save config": Lưu các bước hiện tại
- "Load config": Tải lại cấu hình đã lưu

## Đóng thành file EXE

### Cách 1: Sử dụng PyInstaller (Khuyên dùng)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed autoclicker.py
```

File exe sẽ được tạo trong thư mục `dist/`

### Cách 2: Sử dụng cx_Freeze

```bash
pip install cx_freeze
python setup.py build
```

### Cách 3: Sử dụng auto-py-to-exe (GUI)

```bash
pip install auto-py-to-exe
auto-py-to-exe
```

## Lưu ý quan trọng

- Chỉ sử dụng cho mục đích học tập và nghiên cứu
- Không vi phạm điều khoản sử dụng của các ứng dụng/game
- Tuân thủ pháp luật hiện hành

## Tính năng

- ✅ Chọn vùng click thay vì điểm cố định
- ✅ Click ngẫu nhiên trong vùng để tránh phát hiện
- ✅ Thời gian delay linh hoạt (cố định + random)
- ✅ Nhiều bước tùy chỉnh
- ✅ Loop tự động
- ✅ Giao diện thân thiện
- ✅ Hotkey F8 tiện lợi
- ✅ Lưu/load cấu hình
