# AutoClicker Pro - Snipping Tool Style (Fixed Overlay)
# =======================================
# ✅ Chọn vùng kiểu Snipping Tool hoạt động ổn định
# ✅ Click ngẫu nhiên trong vùng để tránh bị phát hiện
# ✅ Dễ đóng gói thành EXE bằng PyInstaller

import sys, json, random, time, threading, os, glob
from dataclasses import dataclass, asdict
from typing import List, Optional
from PyQt5 import QtCore, QtGui, QtWidgets
import pyautogui
from pynput import keyboard
from datetime import datetime, timedelta

pyautogui.FAILSAFE = True  # di chuột lên góc trên trái để dừng khẩn

# -------------------- DỮ LIỆU --------------------
@dataclass
class ClickArea:
    name: str
    x1: int
    y1: int
    x2: int
    y2: int
    delay_base: float
    delay_random: float
    enabled: bool = True

# -------------------- LICENSE MANAGER --------------------
class LicenseManager:
    """Quản lý license key và popup quảng cáo"""
    
    def __init__(self):
        self.config_file = "autoclicker_config.json"
        self.license_key = None
        self.last_popup_time = None
        self.popup_interval = 300  # 5 phút (300 giây)
        self.load_config()
        
    def load_config(self):
        """Load cấu hình từ file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.license_key = config.get('license_key', None)
                    self.last_popup_time = config.get('last_popup_time', None)
                    if self.last_popup_time:
                        self.last_popup_time = datetime.fromisoformat(self.last_popup_time)
        except Exception as e:
            print(f"Lỗi load config: {e}")
            
    def save_config(self):
        """Lưu cấu hình ra file"""
        try:
            config = {
                'license_key': self.license_key,
                'last_popup_time': self.last_popup_time.isoformat() if self.last_popup_time else None
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Lỗi save config: {e}")
            
    def validate_license_key(self, key: str) -> bool:
        """Kiểm tra tính hợp lệ của license key"""
        if not key:
            return False
            
        # Chỉ kiểm tra key từ file license_keys.txt
        return self._validate_from_keyfile(key.upper().strip())
        
    def _validate_from_keyfile(self, key: str) -> bool:
        """Kiểm tra key từ file license_keys.txt"""
        try:
            # Tìm file key
            key_files = ["license_keys.txt", "autoclicker_keys.txt"]
            key_files.extend(sorted(glob.glob("autoclicker_keys_*.txt"), reverse=True))
            
            for keyfile in key_files:
                if os.path.exists(keyfile):
                    try:
                        with open(keyfile, 'r', encoding='utf-8') as f:
                            for line in f:
                                line = line.strip()
                                if line and not line.startswith('#') and line.upper() == key:
                                    return True
                    except Exception:
                        continue
        except Exception:
            pass
            
        return False
        

            
    def set_license_key(self, key: str) -> bool:
        """Thiết lập license key"""
        if self.validate_license_key(key):
            self.license_key = key.strip()
            self.save_config()
            return True
        return False
        
    def is_licensed(self) -> bool:
        """Kiểm tra xem có license hợp lệ không"""
        return self.license_key is not None and self.validate_license_key(self.license_key)
        
    def should_show_popup(self) -> bool:
        """Kiểm tra xem có nên hiển thị popup không"""
        if self.is_licensed():
            return False
            
        if self.last_popup_time is None:
            return True
            
        return datetime.now() - self.last_popup_time > timedelta(seconds=self.popup_interval)
        
    def mark_popup_shown(self):
        """Đánh dấu đã hiển thị popup"""
        self.last_popup_time = datetime.now()
        self.save_config()

# -------------------- LICENSE DIALOG --------------------
class LicenseDialog(QtWidgets.QDialog):
    """Dialog hiển thị thông tin liên hệ và nhập license"""
    
    def __init__(self, parent=None, license_manager=None):
        super().__init__(parent)
        self.license_manager = license_manager
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("🔑 AutoClicker Pro - Thông tin License")
        self.setFixedSize(450, 500)
        self.setWindowFlags(QtCore.Qt.Dialog | QtCore.Qt.WindowStaysOnTopHint)
        
        # Main layout
        layout = QtWidgets.QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QtWidgets.QLabel("🎯 AutoClicker Pro")
        header.setStyleSheet("""
            QLabel {
                font-size: 20pt;
                font-weight: bold;
                color: #2196F3;
                text-align: center;
                padding: 10px;
            }
        """)
        header.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(header)
        
        # Info frame
        info_frame = QtWidgets.QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #e3f2fd;
                border: 2px solid #2196F3;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        info_layout = QtWidgets.QVBoxLayout(info_frame)
        
        # Message
        message = QtWidgets.QLabel("""
✨ <b>Bạn đang sử dụng phiên bản MIỄN PHÍ</b> ✨

🎁 <b>Tính năng hiện tại:</b>
• ✅ Chọn vùng click không giới hạn
• ✅ Tự động click thông minh
• ✅ Phím tắt F8, F10
• ✅ Giao diện đẹp mắt

💎 <b>Upgrade lên bản PRO để:</b>
• 🚫 Tắt thông báo này
• ⚡ Hỗ trợ ưu tiên 24/7
• 🔄 Cập nhật tính năng mới sớm
• 💝 Ủng hộ developer phát triển

📞 <b>Liên hệ mua license:</b>
        """)
        message.setStyleSheet("""
            QLabel {
                font-size: 11pt;
                line-height: 1.4;
                color: #1565C0;
            }
        """)
        message.setWordWrap(True)
        info_layout.addWidget(message)
        
        # Contact info
        contact_frame = QtWidgets.QFrame()
        contact_frame.setStyleSheet("""
            QFrame {
                background-color: #4CAF50;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        contact_layout = QtWidgets.QHBoxLayout(contact_frame)
        
        whatsapp_icon = QtWidgets.QLabel("📱")
        whatsapp_icon.setStyleSheet("font-size: 20pt;")
        
        contact_text = QtWidgets.QLabel("WhatsApp: <b>0989057191</b>")
        contact_text.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14pt;
                font-weight: bold;
            }
        """)
        
        contact_layout.addWidget(whatsapp_icon)
        contact_layout.addWidget(contact_text)
        contact_layout.addStretch()
        
        info_layout.addWidget(contact_frame)
        layout.addWidget(info_frame)
        
        # License input
        license_group = QtWidgets.QGroupBox("🔐 Đã có License Key?")
        license_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 11pt;
                color: #FF9800;
                border: 2px solid #FF9800;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)
        license_layout = QtWidgets.QVBoxLayout(license_group)
        
        self.license_input = QtWidgets.QLineEdit()
        self.license_input.setPlaceholderText("Nhập license key của bạn...")
        self.license_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                font-size: 11pt;
                border: 2px solid #ddd;
                border-radius: 4px;
            }
            QLineEdit:focus {
                border-color: #4CAF50;
            }
        """)
        
        activate_btn = QtWidgets.QPushButton("🚀 Kích hoạt License")
        activate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px;
                font-size: 11pt;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        activate_btn.clicked.connect(self.activate_license)
        
        license_layout.addWidget(self.license_input)
        license_layout.addWidget(activate_btn)
        layout.addWidget(license_group)
        
        # Buttons
        button_layout = QtWidgets.QHBoxLayout()
        
        later_btn = QtWidgets.QPushButton("⏰ Để sau")
        later_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                padding: 10px 20px;
                font-size: 11pt;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        later_btn.clicked.connect(self.accept)
        
        button_layout.addStretch()
        button_layout.addWidget(later_btn)
        
        layout.addLayout(button_layout)
        
    def activate_license(self):
        """Kích hoạt license key"""
        key = self.license_input.text().strip()
        
        if not key:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng nhập license key!")
            return
            
        if self.license_manager and self.license_manager.set_license_key(key):
            QtWidgets.QMessageBox.information(self, "Thành công", 
                "🎉 License đã được kích hoạt thành công!\n\n" +
                "✅ Bạn sẽ không còn thấy thông báo này nữa\n" +
                "💎 Cảm ơn bạn đã ủng hộ AutoClicker Pro!")
            self.accept()
        else:
            QtWidgets.QMessageBox.critical(self, "Lỗi", 
                "❌ License key không hợp lệ!\n\n" +
                "Vui lòng kiểm tra lại hoặc liên hệ:\n" +
                "📱 WhatsApp: 0989057191")
            self.license_input.clear()
            self.license_input.setFocus()

# -------------------- OVERLAY CHỌN VÙNG --------------------
class SnippingCapture(QtWidgets.QDialog):
    """Màn hình chọn vùng kiểu Snipping Tool - QDialog VERSION"""
    area_selected = QtCore.pyqtSignal(int, int, int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        print(">>> Khởi tạo SnippingCapture QDialog...")
        
        # QUAN TRỌNG: Khởi tạo TẤT CẢ state variables NGAY LẬP TỨC
        self.selecting = False
        self.start_point = None
        self.end_point = None
        self.completed = False
        
        # Chụp màn hình ngay lập tức
        screen = QtWidgets.QApplication.primaryScreen()
        self.screenshot = screen.grabWindow(0)
        print(f">>> Screenshot: {self.screenshot.width()}x{self.screenshot.height()}")
        
        # SIMPLE window flags
        self.setWindowFlags(
            QtCore.Qt.Dialog |
            QtCore.Qt.FramelessWindowHint |
            QtCore.Qt.WindowStaysOnTopHint
        )
        
        # Set full screen geometry
        self.setGeometry(screen.geometry())
        self.setCursor(QtCore.Qt.CrossCursor)
        self.setMouseTracking(True)
        
        print(">>> SnippingCapture setup hoàn tất!")
    
    def capture_screen(self):
        """Chụp màn hình lại nếu cần - KHÔNG DÙNG NỮA"""
        pass  # Bỏ function này vì gây rắc rối
    def exec_(self):
        """Override exec_ để chạy như modal dialog và không tự tắt"""
        print(">>> Bắt đầu exec_() - dialog sẽ chặn cho đến khi hoàn thành")
        
        # Đảm bảo fullscreen trước khi exec
        screen = QtWidgets.QApplication.primaryScreen()
        self.setGeometry(screen.geometry())
        self.showFullScreen()
        
        return super().exec_()
        
    def accept(self):
        """Override accept để không tự đóng"""
        if self.completed:
            print(">>> Dialog completed - accepting...")
            super().accept()
        else:
            print(">>> Dialog chưa hoàn thành - không accept")
            
    def reject(self):
        """Override reject chỉ cho phép ESC"""
        print(">>> Dialog bị reject (ESC)")
        super().reject()

    def showEvent(self, event):
        """Override showEvent để đảm bảo window hiện đúng cách"""
        super().showEvent(event)
        print(">>> SnippingCapture Dialog đang hiện...")
        
        # Đảm bảo fullscreen
        screen = QtWidgets.QApplication.primaryScreen()
        self.setGeometry(screen.geometry())
        
        # Grab input ngay
        try:
            if self.isVisible():
                self.grabMouse()
                self.grabKeyboard()
                print(">>> Input đã được grab!")
            else:
                print(">>> Window not visible yet, skipping grabMouse/grabKeyboard")
        except Exception as e:
            print(f">>> ❌ Failed to grab input: {e}")
        
        self.raise_()
        self.activateWindow()
        self.setFocus()
        
        print(f">>> Dialog visible: {self.isVisible()}")
        print(f">>> Dialog geometry: {self.geometry()}")
        print(f">>> Screen geometry: {screen.geometry()}")
        
    def closeEvent(self, event):
        """Override closeEvent để cleanup properly"""
        print(">>> SnippingCapture Dialog đóng!")
        try:
            self.releaseMouse()
            self.releaseKeyboard()
        except:
            pass
        super().closeEvent(event)

    def _close_after_capture(self):
        """Helper: release input grabs and close the dialog safely."""
        print(">>> _close_after_capture: releasing grabs and closing dialog")
        try:
            self.releaseMouse()
        except Exception:
            pass
        try:
            self.releaseKeyboard()
        except Exception:
            pass
        try:
            # Use done to ensure exec_() returns
            self.done(QtWidgets.QDialog.Accepted)
        except Exception as e:
            print(f">>> ❌ Error while closing snipping dialog: {e}")

    def paintEvent(self, event):
        """Vẽ overlay với screenshot và selection - VERY VISIBLE VERSION"""
        painter = QtGui.QPainter(self)
        print(f">>> paintEvent được gọi! Rect: {self.rect()}")
        
        # Loại bỏ overlay test màu đỏ để giảm độ mờ
        
        # Vẽ screenshot làm nền (mờ nhẹ hơn để thấy nội dung)
        painter.setOpacity(0.7)  # Giảm độ mờ từ 0.3 lên 0.7
        painter.drawPixmap(self.rect(), self.screenshot, self.screenshot.rect())
        painter.setOpacity(1.0)  # Reset opacity
        
        # Overlay xanh dương nhẹ hơn
        painter.fillRect(self.rect(), QtGui.QColor(0, 100, 255, 50))  # Giảm alpha từ 150 xuống 50

        # Vẽ vùng đang chọn (clear area) - đẹp hơn
        if self.selecting and self.start_point and self.end_point:
            rect = QtCore.QRect(self.start_point, self.end_point).normalized()
            print(f">>> Drawing selection rect: {rect}")
            
            # Vẽ lại ảnh gốc trong vùng chọn (không có overlay)
            painter.drawPixmap(rect, self.screenshot, rect)
            
            # Vẽ viền gradient đẹp hơn
            painter.setPen(QtGui.QPen(QtGui.QColor(0, 255, 0), 4))  # Viền xanh lá
            painter.drawRect(rect)
            
            # Vẽ shadow effect
            shadow_rect = rect.adjusted(2, 2, 2, 2)
            painter.setPen(QtGui.QPen(QtGui.QColor(0, 0, 0, 100), 2))
            painter.drawRect(shadow_rect)
            
            # Hiện kích thước với background đẹp
            if rect.width() > 20 and rect.height() > 20:
                painter.setFont(QtGui.QFont("Segoe UI", 12, QtGui.QFont.Bold))
                size_text = f"📐 {rect.width()} × {rect.height()} px"
                
                # Background cho text kích thước
                text_rect = painter.fontMetrics().boundingRect(size_text)
                text_pos = QtCore.QPoint(rect.left() + 5, rect.top() - 25)
                text_rect.moveTopLeft(text_pos)
                text_rect.adjust(-5, -2, 5, 2)
                
                painter.setBrush(QtGui.QColor(0, 0, 0, 150))
                painter.setPen(QtGui.QPen(QtGui.QColor(0, 255, 0), 1))
                painter.drawRoundedRect(text_rect, 4, 4)
                
                painter.setPen(QtGui.QColor(255, 255, 255))
                painter.drawText(text_pos.x(), text_pos.y() + 12, size_text)

        # Hướng dẫn đẹp hơn với background gradient
        painter.setPen(QtGui.QColor(255, 255, 255))
        painter.setFont(QtGui.QFont("Segoe UI", 14, QtGui.QFont.Bold))
        instruction = "🖱️ Kéo thả để chọn vùng • ESC để hủy"
        
        # Background gradient cho text
        text_rect = painter.fontMetrics().boundingRect(instruction)
        text_rect.moveTopLeft(QtCore.QPoint(20, 20))
        text_rect.adjust(-10, -5, 10, 5)
        
        # Vẽ background với bo góc
        painter.setBrush(QtGui.QColor(0, 0, 0, 180))
        painter.setPen(QtGui.QPen(QtGui.QColor(255, 255, 255, 100), 2))
        painter.drawRoundedRect(text_rect, 8, 8)
        
        painter.setPen(QtGui.QColor(255, 255, 255))
        painter.drawText(30, 40, instruction)
        
        print(">>> paintEvent hoàn thành!")

    def mousePressEvent(self, event):
        """Bắt đầu chọn vùng"""
        print(f">>> Mouse press tại: {event.pos()}")
        if event.button() == QtCore.Qt.LeftButton:
            self.selecting = True
            self.start_point = event.pos()
            self.end_point = event.pos()
            self.update()

    def mouseMoveEvent(self, event):
        """Cập nhật vùng đang chọn"""
        if self.selecting and self.start_point:
            self.end_point = event.pos()
            # Light-weight debug: print current local coords (throttled visually by event rate)
            try:
                print(f">>> DEBUG mouseMove: start={self.start_point}, end={self.end_point}")
            except Exception:
                pass
            self.update()

    def mouseReleaseEvent(self, event):
        """Hoàn thành chọn vùng"""
        print(f">>> Mouse release tại: {event.pos()}")
        if event.button() == QtCore.Qt.LeftButton and self.selecting:
            self.selecting = False
            
            if self.start_point and self.end_point:
                # Dump start/end widget-local points for debug
                try:
                    print(f">>> DEBUG release points (widget): start_point={self.start_point}, end_point={self.end_point}")
                except Exception:
                    pass
                # Widget-local rect for drawing
                rect = QtCore.QRect(self.start_point, self.end_point).normalized()
                print(f">>> Vùng chọn (widget coords): {rect}")

                # Convert to global (screen) coordinates before emitting.
                # Use mapToGlobal to handle DPI / multi-monitor correctly.
                g_start = self.mapToGlobal(rect.topLeft())
                g_end = self.mapToGlobal(rect.bottomRight())
                g_rect = QtCore.QRect(g_start, g_end).normalized()
                print(f">>> Vùng chọn (global coords): {g_rect}")

                if rect.width() >= 10 and rect.height() >= 10:
                    x1, y1 = g_rect.x(), g_rect.y()
                    x2, y2 = g_rect.x() + g_rect.width(), g_rect.y() + g_rect.height()
                    print(f">>> 🚀 EMIT SIGNAL: area_selected({x1}, {y1}, {x2}, {y2})")
                    # Extra debug: show pixel values and rect tuple
                    try:
                        print(f">>> DEBUG emit rect global (x1,y1,x2,y2)=({x1},{y1},{x2},{y2}), size=({g_rect.width()}x{g_rect.height()})")
                    except Exception:
                        pass
                    self.area_selected.emit(x1, y1, x2, y2)
                    self.completed = True
                    print(">>> ⏹️ Đóng dialog sau khi emit... scheduling safe close")
                    # Schedule a short delayed close so grab/release can be handled safely
                    QtCore.QTimer.singleShot(50, self._close_after_capture)
                else:
                    print(">>> Vùng chọn quá nhỏ, bỏ qua...")

    def keyPressEvent(self, event):
        """Xử lý phím ESC để hủy"""
        print(f">>> Key press: {event.key()}")
        if event.key() == QtCore.Qt.Key_Escape:
            print(">>> ESC pressed - đóng dialog...")
            self.reject()  # Đóng dialog với kết quả Cancel
        super().keyPressEvent(event)

# -------------------- WORKER CLICK --------------------
class ClickWorker(QtCore.QThread):
    status_updated = QtCore.pyqtSignal(str)
    finished = QtCore.pyqtSignal()

    def __init__(self, areas: List[ClickArea], loop_mode: bool):
        super().__init__()
        self.areas = areas
        self.loop_mode = loop_mode
        self.running = True

    def stop(self):
        self.running = False

    def run(self):
        active_areas = [a for a in self.areas if a.enabled]
        if not active_areas:
            self.status_updated.emit("❌ Không có vùng nào được kích hoạt")
            return
        count = 0
        while self.running:
            for area in active_areas:
                if not self.running:
                    break
                x = random.randint(min(area.x1, area.x2), max(area.x1, area.x2))
                y = random.randint(min(area.y1, area.y2), max(area.y1, area.y2))
                try:
                    pyautogui.click(x, y)
                    count += 1
                    self.status_updated.emit(f"#{count}: Click {area.name} tại ({x},{y})")
                except Exception as e:
                    self.status_updated.emit(f"Lỗi click: {e}")
                    self.running = False
                    break
                delay = area.delay_base + random.uniform(0, area.delay_random)
                for _ in range(int(delay * 10)):
                    if not self.running:
                        break
                    time.sleep(0.1)
            if not self.loop_mode:
                break
        self.status_updated.emit("⏹️ Dừng")
        self.finished.emit()

# -------------------- DIALOG THIẾT LẬP VÙNG --------------------
class AreaDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, area: ClickArea = None):
        super().__init__(parent)
        self.parent_window = parent
        # Track whether dialog already auto-added the area to parent
        self._auto_added = False
        # QUAN TRỌNG: Không tạo area mới nếu đã có
        if area is not None:
            self.area = area
            print(f">>> 🔄 Dùng area có sẵn: ({area.x1}, {area.y1}) → ({area.x2}, {area.y2})")
        else:
            self.area = ClickArea("Vùng mới", 0, 0, 0, 0, 2.0, 1.0)
            print(">>> ➕ Tạo area mới")
        self.setWindowTitle("Thiết lập vùng click")
        self.setFixedSize(400, 300)

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(QtWidgets.QLabel("Tên vùng:"))
        self.name_edit = QtWidgets.QLineEdit(self.area.name)
        layout.addWidget(self.name_edit)

        self.rect_label = QtWidgets.QLabel("❌ Chưa chọn vùng")
        self.rect_label.setMinimumHeight(50)  # Đảm bảo có chiều cao
        self.rect_label.setWordWrap(True)     # Cho phép xuống dòng
        self.rect_label.setStyleSheet("color: red; padding: 8px; background: #ffebee; border-radius: 4px; font-weight: bold; border: 1px solid red;")
        layout.addWidget(self.rect_label)
        self.update_rect_label()  # Update sau khi add vào layout

        btn_row = QtWidgets.QHBoxLayout()
        self.capture_btn = QtWidgets.QPushButton("📸 Chọn vùng (kéo thả)")
        self.capture_btn.clicked.connect(self.start_capture)
        self.manual_btn = QtWidgets.QPushButton("✏️ Nhập thủ công")
        self.manual_btn.clicked.connect(self.manual_input)
        btn_row.addWidget(self.capture_btn)
        btn_row.addWidget(self.manual_btn)
        layout.addLayout(btn_row)

        form = QtWidgets.QFormLayout()
        self.delay_spin = QtWidgets.QDoubleSpinBox()
        self.delay_spin.setRange(0.1, 60.0)
        self.delay_spin.setValue(self.area.delay_base)
        self.random_spin = QtWidgets.QDoubleSpinBox()
        self.random_spin.setRange(0.0, 10.0)
        self.random_spin.setValue(self.area.delay_random)
        form.addRow("Delay cơ bản (s):", self.delay_spin)
        form.addRow("Random thêm (s):", self.random_spin)
        layout.addLayout(form)

        btn_box = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)

    def update_rect_label(self):
        # Treat area as empty only when all coordinates are zero.
        if self.area.x1 == 0 and self.area.y1 == 0 and self.area.x2 == 0 and self.area.y2 == 0:
            text = "❌ Chưa chọn vùng"
            self.rect_label.setText(text)
            self.rect_label.setStyleSheet("color: red; padding: 8px; background: #ffebee; border-radius: 4px; font-weight: bold;")
            print(f">>> 📝 Cập nhật label: {text}")
        else:
            width = abs(self.area.x2 - self.area.x1)
            height = abs(self.area.y2 - self.area.y1)
            text = f"✅ Vùng: ({self.area.x1},{self.area.y1}) → ({self.area.x2},{self.area.y2})\n📏 Kích thước: {width}×{height} pixels"
            self.rect_label.setText(text)
            self.rect_label.setStyleSheet("color: green; padding: 8px; background: #e8f5e8; border-radius: 4px; font-weight: bold;")
            print(f">>> 📝 Cập nhật label: {text}")
            
        # FORCE hiển thị label
        self.rect_label.setVisible(True)
        self.rect_label.show()
        self.rect_label.raise_()
        
        # Force parent layout update
        if self.rect_label.parent():
            self.rect_label.parent().update()
        
        self.rect_label.repaint()
        QtWidgets.QApplication.processEvents()
        
        print(f">>> 🖼️ Label visible: {self.rect_label.isVisible()}, size: {self.rect_label.size()}")
        print(f">>> 🖼️ Label text: '{self.rect_label.text()}'")
        print(f">>> 🖼️ Label geometry: {self.rect_label.geometry()}")

    def start_capture(self):
        """Ẩn UI và bật overlay chọn vùng - MODAL DIALOG VERSION"""
        print(">>> Bắt đầu chọn vùng...")
        
        # Ẩn TẤT CẢ UI và đợi để chụp desktop sạch
        if self.parent_window:
            self.parent_window.hide()
        self.hide()
        
        # Đợi lâu hơn để UI ẩn hoàn toàn
        QtWidgets.QApplication.processEvents()
        
        def delayed_capture():
            print(">>> UI đã ẩn, bắt đầu capture...")
            try:
                # Tạo dialog KHÔNG có parent để tránh dependency
                self.capture = SnippingCapture(None)  # None parent
                
                print(">>> 🔗 Kết nối signal area_selected...")
                self.capture.area_selected.connect(self.on_area_selected_and_close)  # ĐỔI TÊN
                print(f">>> 🎯 Signal connected to: {self.on_area_selected_and_close}")
                
                print(">>> Chạy dialog exec_()...")
                result = self.capture.exec_()
                
                print(f">>> Dialog kết thúc với result: {result}")
                # Debug: print the dialog's area after capture returns
                try:
                    print(f">>> DEBUG after capture: dialog.area = {asdict(self.area)}")
                except Exception:
                    pass
                
                # Cleanup dialog
                if hasattr(self, 'capture'):
                    self.capture.deleteLater()
                    self.capture = None
                
            except Exception as e:
                print(f">>> LỖI tạo overlay: {e}")
                import traceback
                traceback.print_exc()
            
            finally:
                # LUÔN LUÔN hiện lại UI
                print(">>> Hiện lại UI...")
                QtWidgets.QApplication.processEvents()
                
                if self.parent_window:
                    self.parent_window.showNormal()
                    self.parent_window.raise_()
                    self.parent_window.activateWindow()
                
                self.showNormal()
                self.raise_()
                self.activateWindow()
                
                QtWidgets.QApplication.processEvents()
                print(">>> UI đã được khôi phục!")
        
        # Delay 1 giây để UI ẩn hoàn toàn trước khi chụp
        QtCore.QTimer.singleShot(1000, delayed_capture)

    def on_area_selected(self, x1, y1, x2, y2):
        print(f">>> 🎯 VỊ TRÍ ĐÃ NHẬN: x1={x1}, y1={y1}, x2={x2}, y2={y2}")
        self.area.x1, self.area.y1, self.area.x2, self.area.y2 = x1, y1, x2, y2
        print(f">>> 💾 Đã lưu vào area: ({self.area.x1}, {self.area.y1}) → ({self.area.x2}, {self.area.y2})")
        
        # Force update UI
        self.update_rect_label()
        print(">>> 🔄 Đã update rect label")
        
        # Force repaint dialog
        self.repaint()
        self.update()
        QtWidgets.QApplication.processEvents()
        
        if self.parent_window:
            self.parent_window.showNormal()
            self.parent_window.raise_()
            self.parent_window.activateWindow()
            # Force update parent
            self.parent_window.repaint()
            self.parent_window.update()
        
        self.showNormal() 
        self.raise_()
        self.activateWindow()
        self.setFocus()
        
        # Multiple process events để đảm bảo UI refresh
        for _ in range(3):
            QtWidgets.QApplication.processEvents()
            
        print(">>> ✅ HOÀN TẤT IMPORT VỊ TRÍ - TỰ ĐỘNG!")
    
    def on_area_selected_and_close(self, x1, y1, x2, y2):
        """Nhận vùng và TỰ ĐỘNG đóng dialog như Snipping Tool"""
        print(f">>> 🎯 AUTO-IMPORT: ({x1}, {y1}) → ({x2}, {y2})")
        
        # Import vùng
        # Apply the coordinates into the dialog's area model (update UI)
        self.on_area_selected(x1, y1, x2, y2)

        # Then auto-close the AreaDialog by accepting it after a short delay.
        # Do NOT modify the parent's area list here — that is handled centrally in add_area()
        print(">>> 🚀 TỰ ĐỘNG ĐÓNG DIALOG (accept) ... calling auto_accept now")
        # Try to force-close the capture overlay immediately (avoid it staying visible)
        try:
            if hasattr(self, 'capture') and self.capture is not None:
                try:
                    print(">>> Forcing capture dialog to close now...")
                    # call the helper which releases grabs and finishes the capture dialog
                    if hasattr(self.capture, '_close_after_capture'):
                        self.capture._close_after_capture()
                    else:
                        self.capture.done(QtWidgets.QDialog.Accepted)
                except Exception as e:
                    print(f">>> ❌ Error forcing capture close: {e}")
        except Exception:
            pass

        # Now auto-save and accept the AreaDialog so parent receives the new area immediately
        try:
            self.auto_accept()
        except Exception as e:
            print(f">>> ❌ Exception in auto_accept(): {e}")
        
    def auto_accept(self):
        """Tự động accept dialog và lưu area"""
        print(">>> ✅ AUTO ACCEPT - Kiểm tra và lưu area ngay...")

        # Lấy area và validate
        area = self.get_area()

        # Kiểm tra hợp lệ: chỉ reject nếu tất cả toạ độ bằng 0
        if area.x1 == 0 and area.y1 == 0 and area.x2 == 0 and area.y2 == 0:
            print(">>> ❌ Area không hợp lệ - không lưu")
            self.reject()
            return

        # Nếu có parent, thêm an toàn vào danh sách parent (tránh race conditions)
        if self.parent_window and hasattr(self.parent_window, 'areas'):
            # Tránh duplicate: kiểm tra theo toạ độ
            exists = any(
                existing.x1 == area.x1 and existing.y1 == area.y1 and
                existing.x2 == area.x2 and existing.y2 == area.y2
                for existing in self.parent_window.areas
            )
            if not exists:
                try:
                    print(f">>> 🎯 AUTO-APPEND: {area.name}")
                    new_area = ClickArea(area.name, area.x1, area.y1, area.x2, area.y2, area.delay_base, area.delay_random, area.enabled)
                    # Append immediately
                    self.parent_window.areas.append(new_area)
                    # Ensure UI refresh happens on the next event loop tick
                    try:
                        QtCore.QTimer.singleShot(0, self.parent_window.refresh_table)
                    except Exception:
                        # Fallback: direct call
                        self.parent_window.refresh_table()
                    self._auto_added = True
                    print(">>> ✅ AUTO-APPEND success")
                    # Debug prints
                    try:
                        print(f">>> DEBUG: parent.areas length = {len(self.parent_window.areas)}")
                        print(f">>> DEBUG parent.areas JSON:")
                        print(json.dumps([asdict(a) for a in self.parent_window.areas], ensure_ascii=False, indent=2))
                    except Exception:
                        pass
                    # GUI confirmation
                    try:
                        QtWidgets.QMessageBox.information(self.parent_window, "Đã thêm vùng", f"Đã thêm vùng: {new_area.name}\nKích thước: {new_area.x2-new_area.x1}×{new_area.y2-new_area.y1}")
                    except Exception:
                        pass
                except Exception as e:
                    print(f">>> ❌ Lỗi khi auto-add vào parent: {e}")
            else:
                print(">>> ℹ️ Area đã tồn tại, không thêm")
        else:
            print(">>> ℹ️ Không có parent để thêm area (dialog dùng độc lập)")

        # Accept after appending so add_area() knows dialog returned Accepted
        print(">>> ✅ Accepting dialog now")
        self.accept()

    def manual_input(self):
        x1, ok1 = QtWidgets.QInputDialog.getInt(self, "X1", "Tọa độ X1:", self.area.x1)
        if not ok1: return
        y1, ok2 = QtWidgets.QInputDialog.getInt(self, "Y1", "Tọa độ Y1:", self.area.y1)
        if not ok2: return
        x2, ok3 = QtWidgets.QInputDialog.getInt(self, "X2", "Tọa độ X2:", self.area.x2)
        if not ok3: return
        y2, ok4 = QtWidgets.QInputDialog.getInt(self, "Y2", "Tọa độ Y2:", self.area.y2)
        if not ok4: return
        self.area.x1, self.area.y1, self.area.x2, self.area.y2 = x1, y1, x2, y2
        self.update_rect_label()

    def get_area(self):
        self.area.name = self.name_edit.text() or "Vùng không tên"
        self.area.delay_base = self.delay_spin.value()
        self.area.delay_random = self.random_spin.value()
        print(f">>> 📤 get_area() trả về: name='{self.area.name}', x1={self.area.x1}, y1={self.area.y1}, x2={self.area.x2}, y2={self.area.y2}")
        return self.area

# -------------------- MAIN WINDOW --------------------
class AutoClickerMain(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.areas: List[ClickArea] = []
        self.worker: Optional[ClickWorker] = None
        self.license_manager = LicenseManager()
        self.popup_timer = QtCore.QTimer()
        self.popup_timer.timeout.connect(self.check_and_show_license_popup)
        self.popup_timer.start(60000)  # Kiểm tra mỗi 1 phút
        self.init_ui()
        self.setup_hotkey()
        
        # Hiển thị popup ngay lần đầu nếu chưa có license
        QtCore.QTimer.singleShot(3000, self.check_and_show_license_popup)  # Delay 3 giây sau khi khởi động

    def init_ui(self):
        self.setWindowTitle("🎯 AutoClicker Pro")
        self.resize(850, 600)  # Tăng kích thước window
        
        # Thiết lập icon và style cho window
        self.setWindowIcon(self.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon))
        
        # Thiết lập stylesheet cho toàn bộ ứng dụng
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QWidget {
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 10pt;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                min-height: 25px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3e8e41;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
                gridline-color: #e0e0e0;
                selection-background-color: #e3f2fd;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }
            QHeaderView::section {
                background-color: #2196F3;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QLabel {
                color: #333;
                font-weight: 500;
            }
            QCheckBox {
                font-size: 10pt;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QCheckBox::indicator:unchecked {
                border: 2px solid #ccc;
                border-radius: 3px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                border: 2px solid #4CAF50;
                border-radius: 3px;
                background-color: #4CAF50;
            }
        """)
        
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QVBoxLayout(central)
        layout.setSpacing(12)  # Tăng khoảng cách giữa các element
        layout.setContentsMargins(20, 20, 20, 20)  # Thêm padding

        # Header cho bảng
        table_header = QtWidgets.QLabel("📋 Danh sách vùng click")
        table_header.setStyleSheet("font-size: 12pt; font-weight: bold; color: #2196F3; margin-bottom: 5px;")
        layout.addWidget(table_header)
        
        self.table = QtWidgets.QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["✓ Kích hoạt", "📝 Tên vùng", "📍 Tọa độ", "⏱️ Thời gian"])
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setMinimumHeight(200)
        layout.addWidget(self.table)

        # Nhóm buttons quản lý vùng
        btns_group = QtWidgets.QGroupBox("🛠️ Quản lý vùng")
        btns_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
                color: #2196F3;
            }
        """)
        btns_layout = QtWidgets.QHBoxLayout(btns_group)
        
        add_btn = QtWidgets.QPushButton("➕ Thêm vùng mới")
        add_btn.setStyleSheet("QPushButton { background-color: #4CAF50; }")
        edit_btn = QtWidgets.QPushButton("✏️ Chỉnh sửa")
        edit_btn.setStyleSheet("QPushButton { background-color: #FF9800; }")
        del_btn = QtWidgets.QPushButton("🗑️ Xóa vùng")
        del_btn.setStyleSheet("QPushButton { background-color: #f44336; }")
        
        add_btn.clicked.connect(self.add_area)
        edit_btn.clicked.connect(self.edit_area)
        del_btn.clicked.connect(self.delete_area)
        
        for btn in [add_btn, edit_btn, del_btn]:
            btn.setMinimumHeight(35)
            btns_layout.addWidget(btn)
        
        layout.addWidget(btns_group)

        # Nhóm điều khiển
        control_group = QtWidgets.QGroupBox("🎮 Điều khiển AutoClick")
        control_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
                color: #2196F3;
            }
        """)
        control_layout = QtWidgets.QVBoxLayout(control_group)
        
        # Checkbox và buttons
        options_layout = QtWidgets.QHBoxLayout()
        self.loop_cb = QtWidgets.QCheckBox("🔁 Lặp vô hạn")
        self.loop_cb.setChecked(True)
        self.loop_cb.setStyleSheet("font-size: 11pt; font-weight: bold;")
        options_layout.addWidget(self.loop_cb)
        options_layout.addStretch()
        control_layout.addLayout(options_layout)
        
        # Buttons điều khiển
        buttons_layout = QtWidgets.QHBoxLayout()
        self.start_btn = QtWidgets.QPushButton("▶️ BẮT ĐẦU (F8)")
        self.start_btn.setStyleSheet("QPushButton { background-color: #4CAF50; font-size: 12pt; }")
        self.start_btn.setMinimumHeight(40)
        
        self.stop_btn = QtWidgets.QPushButton("⏹️ DỪNG (F10)")
        self.stop_btn.setStyleSheet("QPushButton { background-color: #f44336; font-size: 12pt; }")
        self.stop_btn.setMinimumHeight(40)
        self.stop_btn.setEnabled(False)
        
        self.start_btn.clicked.connect(self.start_click)
        self.stop_btn.clicked.connect(self.stop_click)
        
        buttons_layout.addWidget(self.start_btn)
        buttons_layout.addWidget(self.stop_btn)
        control_layout.addLayout(buttons_layout)
        
        layout.addWidget(control_group)

        # Status bar đẹp hơn
        status_frame = QtWidgets.QFrame()
        status_frame.setStyleSheet("""
            QFrame {
                background-color: #e3f2fd;
                border: 1px solid #2196F3;
                border-radius: 4px;
                padding: 8px;
            }
        """)
        status_layout = QtWidgets.QHBoxLayout(status_frame)
        status_layout.setContentsMargins(10, 5, 10, 5)
        
        status_icon = QtWidgets.QLabel("📊")
        status_icon.setStyleSheet("font-size: 14pt;")
        self.status = QtWidgets.QLabel("⏸️ Sẵn sàng - Phím tắt: F8 (Bật/Tắt) | F10 (Dừng khẩn cấp)")
        self.status.setStyleSheet("color: #1976d2; font-weight: bold; font-size: 11pt;")
        
        status_layout.addWidget(status_icon)
        status_layout.addWidget(self.status)
        status_layout.addStretch()
        
        layout.addWidget(status_frame)

        # License menu
        self.create_license_menu()

    def create_license_menu(self):
        """Tạo menu license"""
        menubar = self.menuBar()
        
        # License menu
        license_menu = menubar.addMenu("🔑 License")
        
        # Show license info
        show_info_action = QtWidgets.QAction("📋 Thông tin License", self)
        show_info_action.triggered.connect(self.show_license_dialog)
        license_menu.addAction(show_info_action)
        
        # Enter license key
        enter_key_action = QtWidgets.QAction("🔐 Nhập License Key", self)
        enter_key_action.triggered.connect(self.enter_license_key)
        license_menu.addAction(enter_key_action)
        
        license_menu.addSeparator()
        
        # Contact
        contact_action = QtWidgets.QAction("📞 Liên hệ mua License", self)
        contact_action.triggered.connect(self.show_contact_info)
        license_menu.addAction(contact_action)
        
    def show_license_dialog(self):
        """Hiển thị dialog thông tin license"""
        if self.license_manager.is_licensed():
            QtWidgets.QMessageBox.information(self, "License Info", 
                "🎉 Bạn đang sử dụng phiên bản PRO!\n\n" +
                "✅ License đã được kích hoạt\n" +
                "💎 Cảm ơn bạn đã ủng hộ AutoClicker Pro!")
        else:
            dialog = LicenseDialog(self, self.license_manager)
            dialog.exec_()
            
    def enter_license_key(self):
        """Nhập license key"""
        key, ok = QtWidgets.QInputDialog.getText(self, "Nhập License Key", 
            "License Key:", QtWidgets.QLineEdit.Normal, "")
            
        if ok and key:
            if self.license_manager.set_license_key(key):
                QtWidgets.QMessageBox.information(self, "Thành công", 
                    "🎉 License đã được kích hoạt thành công!")
            else:
                QtWidgets.QMessageBox.critical(self, "Lỗi", 
                    "❌ License key không hợp lệ!\n\n" +
                    "Liên hệ: WhatsApp 0989057191")
                    
    def show_contact_info(self):
        """Hiển thị thông tin liên hệ"""
        QtWidgets.QMessageBox.information(self, "Liên hệ", 
            "📱 WhatsApp: 0989057191\n\n" +
            "💰 Giá license chỉ từ 50k\n" +
            "🚀 Hỗ trợ 24/7\n" +
            "💎 Tắt quảng cáo vĩnh viễn")
            
    def check_and_show_license_popup(self):
        """Kiểm tra và hiển thị popup license nếu cần"""
        if self.license_manager.should_show_popup():
            dialog = LicenseDialog(self, self.license_manager)
            dialog.exec_()
            self.license_manager.mark_popup_shown()

    def refresh_table(self):
        self.table.setRowCount(len(self.areas))
        for i, a in enumerate(self.areas):
            cb = QtWidgets.QCheckBox()
            cb.setChecked(a.enabled)
            cb.stateChanged.connect(lambda s, idx=i: self.toggle_area(idx, s))
            self.table.setCellWidget(i, 0, cb)
            self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(a.name))
            self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(f"({a.x1},{a.y1})→({a.x2},{a.y2})"))
            self.table.setItem(i, 3, QtWidgets.QTableWidgetItem(f"{a.delay_base}+{a.delay_random}s"))
        # Debug: ensure table row count matches areas
        try:
            print(f">>> DEBUG refresh_table: areas={len(self.areas)}, table.rows={self.table.rowCount()}")
        except Exception:
            pass

    def toggle_area(self, idx, s):
        if 0 <= idx < len(self.areas):
            self.areas[idx].enabled = (s == QtCore.Qt.Checked)

    def add_area(self):
        dlg = AreaDialog(self)
        result = dlg.exec_()
        
        if result == QtWidgets.QDialog.Accepted:
            # Kiểm tra xem có đã auto-add chưa
            a = dlg.get_area()
            print(f">>> 📋 Kiểm tra area sau khi dialog đóng: x1={a.x1}, y1={a.y1}, x2={a.x2}, y2={a.y2}")
            
            # Nếu area đã có tọa độ hợp lệ nhưng chưa có trong list
            if not (a.x1 == 0 and a.y1 == 0 and a.x2 == 0 and a.y2 == 0):
                # Check xem đã có trong list chưa (tránh duplicate)
                already_exists = any(
                    existing.x1 == a.x1 and existing.y1 == a.y1 and 
                    existing.x2 == a.x2 and existing.y2 == a.y2 
                    for existing in self.areas
                )
                # Nếu dialog đã tự thêm (auto_accept), tránh thêm lần nữa
                if getattr(dlg, '_auto_added', False):
                    print(">>> ℹ️ Dialog đã tự động thêm area; bỏ qua append")
                elif not already_exists:
                    print(f">>> ✅ Area chưa có trong list, thêm vào...")
                    self.areas.append(a)
                    self.refresh_table()
                else:
                    print(f">>> ℹ️ Area đã tồn tại trong list (bỏ qua)")
            else:
                QtWidgets.QMessageBox.warning(self, "Lỗi", "Chưa chọn vùng!")
        else:
            print(">>> ❌ Dialog bị cancel")

    def edit_area(self):
        row = self.table.currentRow()
        if row < 0: return
        dlg = AreaDialog(self, self.areas[row])
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            self.areas[row] = dlg.get_area()
            self.refresh_table()

    def delete_area(self):
        row = self.table.currentRow()
        if row < 0: return
        del self.areas[row]
        self.refresh_table()

    def start_click(self):
        if not self.areas:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Chưa có vùng!")
            return
            
        # Hiển thị status khác nhau tùy theo license
        if self.license_manager.is_licensed():
            status_prefix = "💎 PRO: "
        else:
            status_prefix = "🆓 FREE: "
            
        self.worker = ClickWorker(self.areas, self.loop_cb.isChecked())
        self.worker.status_updated.connect(lambda msg: self.status.setText(status_prefix + msg))
        self.worker.finished.connect(self.on_finished)
        self.worker.start()
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

    def stop_click(self):
        if self.worker:
            self.worker.stop()

    def on_finished(self):
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        # Hiển thị status khác nhau tùy theo license
        if self.license_manager.is_licensed():
            self.status.setText("💎 PRO: ⏹️ Đã dừng - Phím tắt: F8 (Bật/Tắt) | F10 (Dừng khẩn cấp)")
        else:
            self.status.setText("🆓 FREE: ⏹️ Đã dừng - Phím tắt: F8 (Bật/Tắt) | F10 (Dừng khẩn cấp)")

    def setup_hotkey(self):
        def on_press(key):
            try:
                if key == keyboard.Key.f8:
                    QtCore.QMetaObject.invokeMethod(self, "toggle_run", QtCore.Qt.QueuedConnection)
                elif key == keyboard.Key.f10:  # Thêm phím tắt F10 để dừng
                    QtCore.QMetaObject.invokeMethod(self, "force_stop", QtCore.Qt.QueuedConnection)
            except Exception:
                pass
        listener = keyboard.Listener(on_press=on_press, daemon=True)
        listener.start()

    @QtCore.pyqtSlot()
    def toggle_run(self):
        if self.worker and self.worker.isRunning():
            self.stop_click()
        else:
            self.start_click()

    @QtCore.pyqtSlot()
    def force_stop(self):
        """Phím F10 để dừng khẩn cấp"""
        if self.worker and self.worker.isRunning():
            self.stop_click()
            self.status.setText("🛑 Dừng khẩn cấp (F10)")

# -------------------- MAIN --------------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    w = AutoClickerMain()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__": 
    main()
