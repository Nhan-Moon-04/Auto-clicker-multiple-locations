# 🔐 AutoClicker Pro - Hệ thống License Key

## 📋 Tổng quan

AutoClicker Pro sử dụng hệ thống **1000 key bảo mật** được tạo ngẫu nhiên với thuật toán mã hóa cao cấp.

## 🔑 Các loại Key

### 📄 **Key từ File TXT (Khuyên dùng)**

- **File**: `license_keys.txt` hoặc `autoclicker_keys_*.txt`
- **Số lượng**: 1000 key ngẫu nhiên
- **Format**: Nhiều định dạng khác nhau (8-4-4, 4-4-4-4, v.v.)
- **Bảo mật**: SIÊU CAO (Cryptographic random)

### 🔐 **Key Hardcode (Dự phòng)**

- `AUTOCLICKER-PRO-2025`
- `PREMIUM-USER-VIP`
- `TAMPHUC-DEVELOPER`
- `FULL-VERSION-KEY`

## 🚀 Cách sử dụng

### **1. Tạo 1000 Key**

```bash
python generate_1000_keys.py
```

→ Tạo file: `autoclicker_keys_YYYYMMDD_HHMMSS.txt`

### **2. Setup cho App**

```bash
# Copy file key
copy autoclicker_keys_20251008_140627.txt license_keys.txt

# Hoặc rename trực tiếp
ren autoclicker_keys_*.txt license_keys.txt
```

### **3. Test Key**

- Chạy app: `python autoclicker.py`
- Nhập bất kỳ key nào từ file `license_keys.txt`
- VD: `235-R4C-XDU-3YL-3DA`

## 🏪 Quy trình bán hàng

### **Bước 1: Chuẩn bị**

1. Tạo 1000 key bằng tool
2. Copy file key vào thư mục app
3. Test vài key để đảm bảo hoạt động

### **Bước 2: Bán key cho khách**

1. **Khách hàng liên hệ**: WhatsApp 0989057191
2. **Báo giá**: 50.000đ/key (có thể thay đổi)
3. **Gửi key**: Copy 1 key từ file txt
4. **Hướng dẫn**: Khách nhập key vào app

### **Bước 3: Quản lý key đã bán**

- Đánh dấu key đã bán trong file Excel
- Hoặc tách key đã bán ra file riêng
- Track revenue và statistics

## 📊 Ưu điểm hệ thống

### ✅ **Bảo mật cao**

- Key được tạo bằng `secrets.choice()` (cryptographic random)
- Không có pattern cố định → Khó crack
- Không hardcode trong source → An toàn

### ✅ **Dễ quản lý**

- 1000 key trong 1 file TXT
- Format đa dạng, dễ phân biệt
- Có thể track bán hàng bằng Excel

### ✅ **Scalable**

- Có thể tạo thêm key bất cứ lúc nào
- App tự động tìm file key mới nhất
- Support nhiều file key cùng lúc

### ✅ **User-friendly**

- Key dễ nhập (bỏ I,O,0,1 gây nhầm lẫn)
- Length hợp lý (16-20 chars)
- Format đẹp với separator

## 🔧 Advanced

### **Multi-file Support**

App sẽ tìm key theo thứ tự:

1. `license_keys.txt` (primary)
2. `autoclicker_keys.txt` (secondary)
3. `autoclicker_keys_*.txt` (newest first)

### **Backup Strategy**

```bash
# Tạo multiple batches
python generate_1000_keys.py  # Batch 1: 1000 keys
python generate_1000_keys.py  # Batch 2: 1000 keys
python generate_1000_keys.py  # Batch 3: 1000 keys
```

→ Tổng cộng: 3000 key để bán

### **Key Validation Priority**

1. **File TXT keys** (highest priority)
2. **Hardcode keys** (fallback)
3. **Algorithm keys** (checksum, date, math)

## 💰 Business Model

### **Pricing Tiers**

- **Basic Key**: 50.000đ (1 key thường)
- **VIP Key**: 100.000đ (key dài + support)
- **Enterprise**: 500.000đ (10 keys + custom)

### **Revenue Tracking**

- 1000 keys × 50.000đ = **50.000.000đ potential**
- Track bán hàng bằng Excel/Google Sheets
- Monitor key activation rate

## 🛡️ Security Notes

### **Để bảo mật key**

1. **Không commit** file key lên Git
2. **Backup** file key ở nơi an toàn
3. **Encrypt** file key nếu cần (7-Zip password)
4. **Separate** key đã bán và chưa bán

### **Khi deploy EXE**

1. **KHÔNG** đóng gói file key vào EXE
2. Để user tự copy file key vào thư mục
3. Hoặc download key từ server riêng

---

## 📞 **Contact**

- **WhatsApp**: 0989057191
- **Developer**: TamPhuc
- **Email**: [Thêm email nếu cần]

**🎯 Chúc bạn kinh doanh thành công!** 💎
