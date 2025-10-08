# AutoClicker Pro - Improved Version
import sys
import json
import random
import time
import threading
from dataclasses import dataclass, asdict
from typing import List, Tuple, Optional

from PyQt5 import QtCore, QtGui, QtWidgets
import pyautogui
from pynput import keyboard

pyautogui.FAILSAFE = True
CONFIG_FILE = "autoclicker_config.json"

@dataclass
class ClickStep:
    name: str
    x1: int
    y1: int 
    x2: int
    y2: int
    delay_base: float
    delay_random_min: float
    delay_random_max: float
    enabled: bool = True

    def get_random_point(self):
        """Trả về điểm ngẫu nhiên trong vùng"""
        x = random.randint(min(self.x1, self.x2), max(self.x1, self.x2))
        y = random.randint(min(self.y1, self.y2), max(self.y1, self.y2))
        return x, y
    
    def get_total_delay(self):
        """Trả về thời gian delay tổng (base + random)"""
        extra = random.uniform(self.delay_random_min, self.delay_random_max)
        return self.delay_base + extra


class ScreenshotSelector(QtWidgets.QWidget):
    """Lớp chọn vùng màn hình như screenshot tools"""
    area_selected = QtCore.pyqtSignal(int, int, int, int)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.rubberband = QtWidgets.QRubberBand(QtWidgets.QRubberBand.Rectangle, self)
        self.origin = QtCore.QPoint()
        
    def setup_ui(self):
        """Thiết lập giao diện fullscreen để chọn vùng"""
        # Ẩn app và chụp màn hình
        self.setWindowFlags(
            QtCore.Qt.FramelessWindowHint | 
            QtCore.Qt.WindowStaysOnTopHint |
            QtCore.Qt.Tool
        )
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        
        # Lấy kích thước màn hình
        screen = QtWidgets.QApplication.primaryScreen()
        self.screenshot = screen.grabWindow(0)
        
        # Tạo overlay mờ
        self.setGeometry(screen.geometry())
        self.setCursor(QtCore.Qt.CrossCursor)
        
    def paintEvent(self, event):
        """Vẽ screenshot với overlay mờ"""
        painter = QtGui.QPainter(self)
        
        # Vẽ screenshot nền
        painter.drawPixmap(0, 0, self.screenshot)
        
        # Tạo overlay mờ đen
        overlay = QtGui.QColor(0, 0, 0, 100)
        painter.fillRect(self.rect(), overlay)
        
        # Hướng dẫn
        painter.setPen(QtGui.QColor(255, 255, 255))
        painter.setFont(QtGui.QFont("Arial", 16))
        painter.drawText(20, 50, "🎯 Kéo để chọn vùng click | ESC để hủy")
        
    def mousePressEvent(self, event):
        """Bắt đầu chọn vùng"""
        if event.button() == QtCore.Qt.LeftButton:
            self.origin = event.pos()
            self.rubberband.setGeometry(QtCore.QRect(self.origin, QtCore.QSize()))
            self.rubberband.show()

    def mouseMoveEvent(self, event):
        """Cập nhật vùng chọn"""
        if not self.origin.isNull():
            self.rubberband.setGeometry(QtCore.QRect(self.origin, event.pos()).normalized())

    def mouseReleaseEvent(self, event):
        """Hoàn thành chọn vùng"""
        if event.button() == QtCore.Qt.LeftButton:
            rect = self.rubberband.geometry()
            if rect.width() > 10 and rect.height() > 10:  # Tối thiểu 10x10 pixel
                self.area_selected.emit(rect.x(), rect.y(), 
                                      rect.x() + rect.width(), 
                                      rect.y() + rect.height())
            self.close()

    def keyPressEvent(self, event):
        """ESC để hủy"""
        if event.key() == QtCore.Qt.Key_Escape:
            self.close()


class ClickerThread(QtCore.QThread):
    """Thread thực hiện auto click"""
    status_updated = QtCore.pyqtSignal(str)
    step_executed = QtCore.pyqtSignal(int, int, int)  # step_index, x, y
    
    def __init__(self, steps: List[ClickStep], loop_enabled: bool):
        super().__init__()
        self.steps = steps
        self.loop_enabled = loop_enabled
        self.running = True
        
    def stop(self):
        self.running = False
        
    def run(self):
        """Chạy auto click"""
        step_count = len([s for s in self.steps if s.enabled])
        if step_count == 0:
            self.status_updated.emit("❌ Không có bước nào được kích hoạt")
            return
            
        self.status_updated.emit(f"🚀 Bắt đầu với {step_count} bước")
        
        while self.running:
            for i, step in enumerate(self.steps):
                if not self.running:
                    break
                    
                if not step.enabled:
                    continue
                    
                # Lấy điểm click ngẫu nhiên
                x, y = step.get_random_point()
                
                # Thực hiện click
                try:
                    pyautogui.click(x, y)
                    self.step_executed.emit(i, x, y)
                    self.status_updated.emit(f"✅ Bước {i+1}: Click ({x},{y}) - {step.name}")
                except Exception as e:
                    self.status_updated.emit(f"❌ Lỗi click: {e}")
                    return
                
                # Delay
                delay_time = step.get_total_delay()
                elapsed = 0
                while elapsed < delay_time and self.running:
                    time.sleep(0.1)
                    elapsed += 0.1
                    
            if not self.loop_enabled:
                break
                
        self.status_updated.emit("⏹️ Dừng")


class StepConfigDialog(QtWidgets.QDialog):
    """Dialog cấu hình bước click"""
    
    def __init__(self, parent=None, step: ClickStep = None):
        super().__init__(parent)
        self.step = step or ClickStep("", 0, 0, 0, 0, 1.0, 0.0, 0.5)
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("⚙️ Cấu hình bước click")
        self.setFixedSize(450, 350)
        
        layout = QtWidgets.QVBoxLayout(self)
        
        # Tên bước
        name_group = QtWidgets.QGroupBox("📝 Tên bước")
        name_layout = QtWidgets.QVBoxLayout(name_group)
        self.name_edit = QtWidgets.QLineEdit(self.step.name)
        self.name_edit.setPlaceholderText("VD: Click nút Menu, Click vật phẩm...")
        name_layout.addWidget(self.name_edit)
        layout.addWidget(name_group)
        
        # Vùng click
        area_group = QtWidgets.QGroupBox("🎯 Vùng click")
        area_layout = QtWidgets.QVBoxLayout(area_group)
        
        self.area_label = QtWidgets.QLabel("Chưa chọn vùng")
        self.update_area_label()
        
        self.select_btn = QtWidgets.QPushButton("📸 Chọn vùng trên màn hình")
        self.select_btn.clicked.connect(self.select_area)
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        area_layout.addWidget(self.area_label)
        area_layout.addWidget(self.select_btn)
        layout.addWidget(area_group)
        
        # Thời gian delay
        timing_group = QtWidgets.QGroupBox("⏱️ Thời gian chờ")
        timing_layout = QtWidgets.QFormLayout(timing_group)
        
        self.delay_base = QtWidgets.QDoubleSpinBox()
        self.delay_base.setRange(0.1, 3600.0)
        self.delay_base.setDecimals(1)
        self.delay_base.setSuffix(" giây")
        self.delay_base.setValue(self.step.delay_base)
        
        self.delay_random_min = QtWidgets.QDoubleSpinBox()
        self.delay_random_min.setRange(0.0, 60.0)
        self.delay_random_min.setDecimals(1)
        self.delay_random_min.setSuffix(" giây")
        self.delay_random_min.setValue(self.step.delay_random_min)
        
        self.delay_random_max = QtWidgets.QDoubleSpinBox()
        self.delay_random_max.setRange(0.0, 60.0)
        self.delay_random_max.setDecimals(1)
        self.delay_random_max.setSuffix(" giây")
        self.delay_random_max.setValue(self.step.delay_random_max)
        
        timing_layout.addRow("Thời gian cố định:", self.delay_base)
        timing_layout.addRow("Random thêm (tối thiểu):", self.delay_random_min)
        timing_layout.addRow("Random thêm (tối đa):", self.delay_random_max)
        
        layout.addWidget(timing_group)
        
        # Buttons
        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def update_area_label(self):
        """Cập nhật label hiển thị vùng đã chọn"""
        if self.step.x1 == 0 and self.step.y1 == 0 and self.step.x2 == 0 and self.step.y2 == 0:
            self.area_label.setText("❌ Chưa chọn vùng")
            self.area_label.setStyleSheet("color: red;")
        else:
            width = abs(self.step.x2 - self.step.x1)
            height = abs(self.step.y2 - self.step.y1)
            self.area_label.setText(f"✅ Vùng: ({self.step.x1},{self.step.y1}) → ({self.step.x2},{self.step.y2})\n📏 Kích thước: {width}×{height} pixels")
            self.area_label.setStyleSheet("color: green;")
        
    def select_area(self):
        """Mở selector để chọn vùng"""
        # Ẩn dialog và main window
        self.hide()
        if self.parent():
            self.parent().hide()
        
        # Delay một chút để UI có thời gian ẩn
        QtCore.QTimer.singleShot(200, self.start_area_selection)
        
    def start_area_selection(self):
        """Bắt đầu chọn vùng sau khi ẩn UI"""
        self.selector = ScreenshotSelector()
        self.selector.area_selected.connect(self.on_area_selected)
        self.selector.showFullScreen()
        
    def on_area_selected(self, x1, y1, x2, y2):
        """Xử lý khi đã chọn vùng"""
        self.step.x1 = x1
        self.step.y1 = y1
        self.step.x2 = x2
        self.step.y2 = y2
        self.update_area_label()
        
        # Hiển thị lại dialog và main window
        if self.parent():
            self.parent().show()
        self.show()
        
    def get_step(self) -> ClickStep:
        """Lấy thông tin bước đã cấu hình"""
        self.step.name = self.name_edit.text() or f"Bước {random.randint(1, 999)}"
        self.step.delay_base = self.delay_base.value()
        self.step.delay_random_min = self.delay_random_min.value()
        self.step.delay_random_max = self.delay_random_max.value()
        
        # Đảm bảo min <= max
        if self.step.delay_random_min > self.step.delay_random_max:
            self.step.delay_random_min, self.step.delay_random_max = \
                self.step.delay_random_max, self.step.delay_random_min
                
        return self.step


class AutoClickerApp(QtWidgets.QMainWindow):
    """Ứng dụng Auto Clicker chính"""
    
    def __init__(self):
        super().__init__()
        self.steps: List[ClickStep] = []
        self.clicker_thread: Optional[ClickerThread] = None
        self.setup_ui()
        self.setup_hotkeys()
        self.load_config()
        
    def setup_ui(self):
        """Thiết lập giao diện người dùng"""
        self.setWindowTitle("🎯 AutoClicker Pro - Phiên bản học tập")
        self.setFixedSize(800, 600)
        
        # Central widget
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout chính
        main_layout = QtWidgets.QHBoxLayout(central_widget)
        
        # Panel trái - Danh sách bước
        left_panel = QtWidgets.QVBoxLayout()
        
        # Tiêu đề
        title = QtWidgets.QLabel("📋 DANH SÁCH CÁC BƯỚC")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50; padding: 5px;")
        left_panel.addWidget(title)
        
        # Bảng hiển thị các bước
        self.steps_table = QtWidgets.QTableWidget()
        self.steps_table.setColumnCount(4)
        self.steps_table.setHorizontalHeaderLabels(["✅", "Tên bước", "Vùng click", "Thời gian"])
        
        # Tùy chỉnh header
        header = self.steps_table.horizontalHeader()
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.Fixed)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        header.setSectionResizeMode(2, QtWidgets.QHeaderView.Stretch)
        header.setSectionResizeMode(3, QtWidgets.QHeaderView.Fixed)
        self.steps_table.setColumnWidth(0, 40)
        self.steps_table.setColumnWidth(3, 100)
        
        left_panel.addWidget(self.steps_table)
        
        # Nút thao tác với bước
        step_buttons = QtWidgets.QHBoxLayout()
        
        self.add_btn = QtWidgets.QPushButton("➕ Thêm bước")
        self.edit_btn = QtWidgets.QPushButton("✏️ Sửa")
        self.delete_btn = QtWidgets.QPushButton("🗑️ Xóa")
        self.move_up_btn = QtWidgets.QPushButton("⬆️")
        self.move_down_btn = QtWidgets.QPushButton("⬇️")
        
        step_buttons.addWidget(self.add_btn)
        step_buttons.addWidget(self.edit_btn)
        step_buttons.addWidget(self.delete_btn)
        step_buttons.addWidget(self.move_up_btn)
        step_buttons.addWidget(self.move_down_btn)
        
        left_panel.addLayout(step_buttons)
        
        # Panel phải - Điều khiển
        right_panel = QtWidgets.QVBoxLayout()
        
        # Cài đặt chung
        settings_group = QtWidgets.QGroupBox("⚙️ CÀI ĐẶT")
        settings_layout = QtWidgets.QVBoxLayout(settings_group)
        
        self.loop_checkbox = QtWidgets.QCheckBox("🔄 Lặp lại vô hạn")
        self.loop_checkbox.setChecked(True)
        
        self.click_count_spin = QtWidgets.QSpinBox()
        self.click_count_spin.setRange(1, 9999)
        self.click_count_spin.setValue(1)
        self.click_count_spin.setEnabled(False)
        
        count_layout = QtWidgets.QHBoxLayout()
        count_layout.addWidget(QtWidgets.QLabel("🔢 Số lần lặp:"))
        count_layout.addWidget(self.click_count_spin)
        
        settings_layout.addWidget(self.loop_checkbox)
        settings_layout.addLayout(count_layout)
        
        right_panel.addWidget(settings_group)
        
        # Điều khiển
        control_group = QtWidgets.QGroupBox("🎮 ĐIỀU KHIỂN")
        control_layout = QtWidgets.QVBoxLayout(control_group)
        
        self.start_btn = QtWidgets.QPushButton("▶️ BẮT ĐẦU (F8)")
        self.stop_btn = QtWidgets.QPushButton("⏹️ DỪNG LẠI (F8)")
        self.stop_btn.setEnabled(False)
        
        # Style cho nút
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)
        
        right_panel.addWidget(control_group)
        
        # Trạng thái
        status_group = QtWidgets.QGroupBox("📊 TRẠNG THÁI")
        status_layout = QtWidgets.QVBoxLayout(status_group)
        
        self.status_label = QtWidgets.QLabel("⏸️ Đã sẵn sàng")
        self.status_label.setStyleSheet("padding: 8px; background-color: #ecf0f1; border-radius: 4px;")
        
        status_layout.addWidget(self.status_label)
        right_panel.addWidget(status_group)
        
        # File operations
        file_group = QtWidgets.QGroupBox("💾 FILE")
        file_layout = QtWidgets.QVBoxLayout(file_group)
        
        file_buttons = QtWidgets.QHBoxLayout()
        self.save_btn = QtWidgets.QPushButton("💾 Lưu")
        self.load_btn = QtWidgets.QPushButton("📂 Mở")
        
        file_buttons.addWidget(self.save_btn)
        file_buttons.addWidget(self.load_btn)
        file_layout.addLayout(file_buttons)
        right_panel.addWidget(file_group)
        
        # Hướng dẫn
        help_group = QtWidgets.QGroupBox("💡 HƯỚNG DẪN")
        help_layout = QtWidgets.QVBoxLayout(help_group)
        
        help_text = QtWidgets.QLabel(
            "• Thêm bước: Click 'Thêm bước' và chọn vùng\n"
            "• Chọn vùng: Kéo chuột để chọn vùng click\n"
            "• F8: Bắt đầu/dừng nhanh\n" 
            "• Chuột góc màn hình: Dừng khẩn cấp"
        )
        help_text.setWordWrap(True)
        help_text.setStyleSheet("color: #7f8c8d; font-size: 11px; padding: 5px;")
        
        help_layout.addWidget(help_text)
        right_panel.addWidget(help_group)
        
        right_panel.addStretch()
        
        # Thêm vào layout chính
        main_layout.addLayout(left_panel, 2)
        main_layout.addLayout(right_panel, 1)
        
        # Kết nối signals
        self.connect_signals()
        
    def connect_signals(self):
        """Kết nối các signal và slot"""
        self.add_btn.clicked.connect(self.add_step)
        self.edit_btn.clicked.connect(self.edit_step)
        self.delete_btn.clicked.connect(self.delete_step)
        self.move_up_btn.clicked.connect(self.move_step_up)
        self.move_down_btn.clicked.connect(self.move_step_down)
        
        self.start_btn.clicked.connect(self.start_clicking)
        self.stop_btn.clicked.connect(self.stop_clicking)
        
        self.save_btn.clicked.connect(self.save_config)
        self.load_btn.clicked.connect(self.load_config)
        
        self.loop_checkbox.toggled.connect(self.on_loop_toggled)
        
    def setup_hotkeys(self):
        """Thiết lập phím tắt F8"""
        def on_f8_pressed(key):
            if hasattr(key, 'name') and key.name == 'f8':
                QtCore.QMetaObject.invokeMethod(self, 'toggle_clicking', QtCore.Qt.QueuedConnection)
                
        self.hotkey_listener = keyboard.Listener(on_press=on_f8_pressed, daemon=True)
        self.hotkey_listener.start()
        
    @QtCore.pyqtSlot()
    def toggle_clicking(self):
        """Toggle start/stop bằng F8"""
        if self.clicker_thread and self.clicker_thread.isRunning():
            self.stop_clicking()
        else:
            self.start_clicking()
            
    def refresh_table(self):
        """Cập nhật bảng hiển thị các bước"""
        self.steps_table.setRowCount(len(self.steps))
        
        for i, step in enumerate(self.steps):
            # Checkbox enable/disable
            checkbox = QtWidgets.QCheckBox()
            checkbox.setChecked(step.enabled)
            checkbox.stateChanged.connect(lambda state, idx=i: self.on_step_toggled(idx, state))
            self.steps_table.setCellWidget(i, 0, checkbox)
            
            # Tên
            self.steps_table.setItem(i, 1, QtWidgets.QTableWidgetItem(step.name))
            
            # Vùng
            area_text = f"({step.x1},{step.y1}) - ({step.x2},{step.y2})" if step.x1 or step.y1 or step.x2 or step.y2 else "Chưa chọn"
            self.steps_table.setItem(i, 2, QtWidgets.QTableWidgetItem(area_text))
            
            # Thời gian
            time_text = f"{step.delay_base}s + {step.delay_random_min}-{step.delay_random_max}s"
            self.steps_table.setItem(i, 3, QtWidgets.QTableWidgetItem(time_text))
            
    def on_step_toggled(self, index: int, state: int):
        """Xử lý khi toggle bước"""
        if 0 <= index < len(self.steps):
            self.steps[index].enabled = (state == QtCore.Qt.Checked)
            
    def on_loop_toggled(self, checked: bool):
        """Xử lý khi toggle loop"""
        self.click_count_spin.setEnabled(not checked)
        
    def add_step(self):
        """Thêm bước mới"""
        dialog = StepConfigDialog(self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            step = dialog.get_step()
            if step.x1 == 0 and step.y1 == 0 and step.x2 == 0 and step.y2 == 0:
                QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn vùng click!")
                return
            self.steps.append(step)
            self.refresh_table()
            
    def edit_step(self):
        """Sửa bước đã chọn"""
        row = self.steps_table.currentRow()
        if row < 0 or row >= len(self.steps):
            QtWidgets.QMessageBox.information(self, "Thông báo", "Vui lòng chọn bước cần sửa!")
            return
            
        dialog = StepConfigDialog(self, self.steps[row])
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            self.steps[row] = dialog.get_step()
            self.refresh_table()
            
    def delete_step(self):
        """Xóa bước đã chọn"""
        row = self.steps_table.currentRow()
        if row < 0 or row >= len(self.steps):
            QtWidgets.QMessageBox.information(self, "Thông báo", "Vui lòng chọn bước cần xóa!")
            return
            
        reply = QtWidgets.QMessageBox.question(
            self, "Xác nhận", "Bạn có chắc muốn xóa bước này?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        
        if reply == QtWidgets.QMessageBox.Yes:
            del self.steps[row]
            self.refresh_table()
            
    def move_step_up(self):
        """Di chuyển bước lên"""
        row = self.steps_table.currentRow()
        if row > 0:
            self.steps[row], self.steps[row-1] = self.steps[row-1], self.steps[row]
            self.refresh_table()
            self.steps_table.setCurrentCell(row-1, 0)
            
    def move_step_down(self):
        """Di chuyển bước xuống"""
        row = self.steps_table.currentRow()
        if 0 <= row < len(self.steps) - 1:
            self.steps[row], self.steps[row+1] = self.steps[row+1], self.steps[row]
            self.refresh_table()
            self.steps_table.setCurrentCell(row+1, 0)
            
    def start_clicking(self):
        """Bắt đầu auto click"""
        if not self.steps:
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Vui lòng thêm ít nhất một bước!")
            return
            
        enabled_steps = [s for s in self.steps if s.enabled]
        if not enabled_steps:
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Vui lòng kích hoạt ít nhất một bước!")
            return
            
        self.clicker_thread = ClickerThread(self.steps, self.loop_checkbox.isChecked())
        self.clicker_thread.status_updated.connect(self.update_status)
        self.clicker_thread.step_executed.connect(self.on_step_executed)
        self.clicker_thread.finished.connect(self.on_clicking_finished)
        
        self.clicker_thread.start()
        
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
    def stop_clicking(self):
        """Dừng auto click"""
        if self.clicker_thread:
            self.clicker_thread.stop()
            
    def on_clicking_finished(self):
        """Xử lý khi hoàn thành clicking"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
    def update_status(self, message: str):
        """Cập nhật trạng thái"""
        self.status_label.setText(message)
        
    def on_step_executed(self, step_index: int, x: int, y: int):
        """Xử lý khi thực hiện bước"""
        # Highlight hàng đang thực hiện
        self.steps_table.selectRow(step_index)
        
    def save_config(self):
        """Lưu cấu hình"""
        data = {
            'steps': [asdict(step) for step in self.steps],
            'loop_enabled': self.loop_checkbox.isChecked()
        }
        
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            QtWidgets.QMessageBox.information(self, "Thành công", f"Đã lưu cấu hình vào {CONFIG_FILE}")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể lưu file: {e}")
            
    def load_config(self):
        """Tải cấu hình"""
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            self.steps = []
            for step_data in data.get('steps', []):
                step = ClickStep(**step_data)
                self.steps.append(step)
                
            self.loop_checkbox.setChecked(data.get('loop_enabled', True))
            self.refresh_table()
            
        except FileNotFoundError:
            pass  # File chưa tồn tại
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể tải file: {e}")


def main():
    """Hàm chính"""
    app = QtWidgets.QApplication(sys.argv)
    
    # Set app info
    app.setApplicationName("AutoClicker Pro")
    app.setApplicationVersion("2.0")
    
    # Show app
    window = AutoClickerApp()
    window.show()
    
    # Run
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()