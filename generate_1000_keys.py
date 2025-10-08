#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple 1000 Key Generator
"""

import random
import string
import secrets
from datetime import datetime

def generate_secure_key():
    """Tạo 1 key bảo mật"""
    # Các ký tự an toàn (bỏ I,O,0,1 để tránh nhầm lẫn)
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    
    # Random các format khác nhau
    formats = [
        "XXXXXXXX-XXXX-XXXX",      # 8-4-4 (17 chars)
        "XXXX-XXXX-XXXX-XXXX",     # 4-4-4-4 (19 chars) 
        "XXXXXX-XXXXXX-XX",        # 6-6-2 (16 chars)
        "XXXXXXXXXXXXXXXXXXXX",     # 20 chars liền
        "XXXXXXXXXXXXXXXX",         # 16 chars liền
        "XXX-XXX-XXX-XXX-XXX",     # 3-3-3-3-3 (19 chars)
        "XX_XXXXXX_XXXXXX",        # 2-6-6 với _ (17 chars)
        "XXXXX_XXXXX_XXXXX"        # 5-5-5 với _ (17 chars)
    ]
    
    # Random chọn format
    format_pattern = random.choice(formats)
    
    # Generate key theo pattern
    key = ""
    for char in format_pattern:
        if char == 'X':
            # Sử dụng cryptographic random cho bảo mật cao
            key += secrets.choice(chars)
        else:
            key += char
    
    return key

# Tạo 1000 keys
def main():
    print("🔑 Generating 1000 secure license keys...")
    print("=" * 50)

    keys = set()  # Dùng set để tránh trùng lặp

    while len(keys) < 1000:
        key = generate_secure_key()
        keys.add(key)
        
        # Progress
        if len(keys) % 100 == 0:
            print(f"✅ Generated {len(keys)}/1000 keys...")

    keys_list = sorted(list(keys))  # Sort để dễ quản lý

    # Lưu vào file TXT
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"autoclicker_keys_{timestamp}.txt"

    with open(filename, 'w', encoding='utf-8') as f:
        f.write("# AutoClicker Pro - Official License Keys\n")
        f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"# Total: {len(keys_list)} keys\n")
        f.write("# Security: HIGH (Cryptographic random)\n")
        f.write("#" + "="*60 + "\n\n")
        
        for key in keys_list:
            f.write(f"{key}\n")

    print(f"\n✅ COMPLETED!")
    print(f"📁 File: {filename}")
    print(f"🔢 Total keys: {len(keys_list)}")

    # Hiển thị 10 key đầu để xem
    print(f"\n🔑 Sample keys (first 10):")
    for i, key in enumerate(keys_list[:10], 1):
        print(f"  {i:2d}. {key}")

    print(f"\n💡 Usage:")
    print(f"1. Copy {filename} to your app folder")
    print(f"2. Rename to 'license_keys.txt'")
    print(f"3. App will validate keys from this file")
    print(f"4. Each key can be sold to 1 customer")

    # Thống kê
    lengths = [len(key) for key in keys_list]
    print(f"\n📊 Statistics:")
    print(f"   Length range: {min(lengths)}-{max(lengths)} characters")
    print(f"   With separators: {sum(1 for k in keys_list if '-' in k or '_' in k)}")
    print(f"   Without separators: {sum(1 for k in keys_list if '-' not in k and '_' not in k)}")

if __name__ == "__main__":
    main()