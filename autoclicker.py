# AutoClicker Pro - Snipping Tool Style (Fixed Overlay)
# =======================================
# ✅ Chọn vùng kiểu Snipping Tool hoạt động ổn định
# ✅ Click ngẫu nhiên trong vùng để tránh bị phát hiện
# ✅ Dễ đóng gói thành EXE bằng PyInstaller

import sys, json, random, time, threading
from dataclasses import dataclass, asdict
from typing import List, Optional
from PyQt5 import QtCore, QtGui, QtWidgets
import pyautogui
from pynput import keyboard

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
        self.grabMouse()
        self.grabKeyboard()
        print(">>> Input đã được grab!")
        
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

    def paintEvent(self, event):
        """Vẽ overlay với screenshot và selection - VERY VISIBLE VERSION"""
        painter = QtGui.QPainter(self)
        print(f">>> paintEvent được gọi! Rect: {self.rect()}")
        
        # TEST: Vẽ màu đỏ toàn màn hình để test
        painter.fillRect(self.rect(), QtGui.QColor(255, 0, 0, 100))  # Đỏ mờ toàn màn hình
        
        # Vẽ screenshot làm nền (nhưng mờ hơn)
        painter.setOpacity(0.3)  # Làm screenshot mờ
        painter.drawPixmap(self.rect(), self.screenshot, self.screenshot.rect())
        painter.setOpacity(1.0)  # Reset opacity
        
        # Overlay xanh dương rõ ràng
        painter.fillRect(self.rect(), QtGui.QColor(0, 100, 255, 150))  # Xanh mờ

        # Vẽ vùng đang chọn (clear area)
        if self.selecting and self.start_point and self.end_point:
            rect = QtCore.QRect(self.start_point, self.end_point).normalized()
            print(f">>> Drawing selection rect: {rect}")
            
            # Vẽ lại ảnh gốc trong vùng chọn (không có overlay)
            painter.drawPixmap(rect, self.screenshot, rect)
            # Vẽ viền vàng rất rõ
            painter.setPen(QtGui.QPen(QtGui.QColor(255, 255, 0), 5))
            painter.drawRect(rect)
            
            # Hiện kích thước
            if rect.width() > 20 and rect.height() > 20:
                painter.setPen(QtGui.QColor(255, 255, 0))
                painter.setFont(QtGui.QFont("Arial", 12, QtGui.QFont.Bold))
                size_text = f"{rect.width()} × {rect.height()}"
                painter.drawText(rect.left() + 5, rect.top() - 8, size_text)

        # Hướng dẫn nhỏ gọn ở góc
        painter.setPen(QtGui.QColor(255, 255, 255))
        painter.setFont(QtGui.QFont("Arial", 12, QtGui.QFont.Bold))
        instruction = "Kéo để chọn • ESC hủy"
        
        # Background nhỏ cho text
        text_rect = painter.fontMetrics().boundingRect(instruction)
        text_rect.moveTopLeft(QtCore.QPoint(10, 10))
        text_rect.adjust(-5, -2, 5, 2)
        painter.fillRect(text_rect, QtGui.QColor(0, 0, 0, 150))
        painter.drawText(15, 25, instruction)
        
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
            self.update()

    def mouseReleaseEvent(self, event):
        """Hoàn thành chọn vùng"""
        print(f">>> Mouse release tại: {event.pos()}")
        if event.button() == QtCore.Qt.LeftButton and self.selecting:
            self.selecting = False
            
            if self.start_point and self.end_point:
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
                    self.area_selected.emit(x1, y1, x2, y2)
                    self.completed = True
                    print(">>> ⏹️ Đóng dialog sau khi emit...")
                    self.accept()  # Đóng dialog với kết quả OK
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
        print(">>> 🚀 TỰ ĐỘNG ĐÓNG DIALOG (accept) ...")
        QtCore.QTimer.singleShot(200, self.auto_accept)
        
    def auto_accept(self):
        """Tự động accept dialog và lưu area"""
        print(">>> ✅ AUTO ACCEPT - Kiểm tra và đóng dialog...")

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
                    print(f">>> 🎯 TỰ ĐỘNG THÊM VÀO DANH SÁCH: {area.name}")
                    self.parent_window.areas.append(area)
                    self.parent_window.refresh_table()
                    # Mark that we already auto-added so parent add_area won't duplicate
                    self._auto_added = True
                    print(">>> ✅ ĐÃ THÊM VÀO DANH SÁCH THÀNH CÔNG!")
                    # Debug: print parent list length and table rows
                    try:
                        print(f">>> DEBUG: parent.areas length = {len(self.parent_window.areas)}")
                        print(f">>> DEBUG: parent.table.rowCount() = {self.parent_window.table.rowCount()}")
                    except Exception as _:
                        pass
                except Exception as e:
                    print(f">>> ❌ Lỗi khi auto-add vào parent: {e}")
        else:
            print(">>> ℹ️ Không có parent để thêm area (dialog dùng độc lập)")

        print(">>> ✅ Area hợp lệ - accept dialog để parent xử lý tiếp")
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
        self.init_ui()
        self.setup_hotkey()

    def init_ui(self):
        self.setWindowTitle("🎯 AutoClicker Pro")
        self.resize(750, 500)
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QVBoxLayout(central)

        self.table = QtWidgets.QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["✓", "Tên", "Vị trí", "Thời gian"])
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        layout.addWidget(self.table)

        btns = QtWidgets.QHBoxLayout()
        add_btn = QtWidgets.QPushButton("➕ Thêm")
        edit_btn = QtWidgets.QPushButton("✏️ Sửa")
        del_btn = QtWidgets.QPushButton("🗑️ Xóa")
        add_btn.clicked.connect(self.add_area)
        edit_btn.clicked.connect(self.edit_area)
        del_btn.clicked.connect(self.delete_area)
        for b in (add_btn, edit_btn, del_btn): btns.addWidget(b)
        layout.addLayout(btns)

        control = QtWidgets.QHBoxLayout()
        self.loop_cb = QtWidgets.QCheckBox("🔁 Lặp vô hạn")
        self.loop_cb.setChecked(True)
        self.start_btn = QtWidgets.QPushButton("▶️ BẮT ĐẦU (F8)")
        self.stop_btn = QtWidgets.QPushButton("⏹️ DỪNG")
        self.stop_btn.setEnabled(False)
        self.start_btn.clicked.connect(self.start_click)
        self.stop_btn.clicked.connect(self.stop_click)
        control.addWidget(self.loop_cb)
        control.addWidget(self.start_btn)
        control.addWidget(self.stop_btn)
        layout.addLayout(control)

        self.status = QtWidgets.QLabel("⏸️ Sẵn sàng")
        layout.addWidget(self.status)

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
        self.worker = ClickWorker(self.areas, self.loop_cb.isChecked())
        self.worker.status_updated.connect(self.status.setText)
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
        self.status.setText("⏹️ Dừng")

    def setup_hotkey(self):
        def on_press(key):
            try:
                if key == keyboard.Key.f8:
                    QtCore.QMetaObject.invokeMethod(self, "toggle_run", QtCore.Qt.QueuedConnection)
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

# -------------------- MAIN --------------------
def main():
    app = QtWidgets.QApplication(sys.argv)
    w = AutoClickerMain()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
