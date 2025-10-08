# AutoClicker Mobile Style - Simple & Clean
import sys
import json
import random
import time
import threading
from dataclasses import dataclass, asdict
from typing import List, Optional

from PyQt5 import QtCore, QtGui, QtWidgets
import pyautogui
from pynput import keyboard

pyautogui.FAILSAFE = True

@dataclass
class ClickPoint:
    name: str
    x1: int
    y1: int 
    x2: int
    y2: int
    delay: float
    random_delay: float
    enabled: bool = True

class AreaSelector(QtWidgets.QWidget):
    """Selector vùng giống app mobile"""
    area_selected = QtCore.pyqtSignal(int, int, int, int)
    
    def __init__(self):
        super().__init__()
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowStaysOnTopHint)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        
        # Chụp màn hình
        screen = QtWidgets.QApplication.primaryScreen()
        self.screenshot = screen.grabWindow(0)
        self.setGeometry(screen.geometry())
        
        self.selecting = False
        self.start_point = None
        self.current_point = None
        self.setCursor(QtCore.Qt.CrossCursor)
        
    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        
        # Vẽ screenshot
        painter.drawPixmap(0, 0, self.screenshot)
        
        # Overlay đen mờ
        overlay = QtGui.QColor(0, 0, 0, 120)
        painter.fillRect(self.rect(), overlay)
        
        # Nếu đang chọn, vẽ vùng chọn
        if self.selecting and self.start_point and self.current_point:
            x1, y1 = self.start_point.x(), self.start_point.y()
            x2, y2 = self.current_point.x(), self.current_point.y()
            
            rect = QtCore.QRect(
                min(x1, x2), min(y1, y2),
                abs(x2 - x1), abs(y2 - y1)
            )
            
            # Vẽ vùng sáng
            painter.fillRect(rect, QtGui.QColor(255, 255, 255, 100))
            
            # Viền
            pen = QtGui.QPen(QtGui.QColor(0, 150, 255), 2)
            painter.setPen(pen)
            painter.drawRect(rect)
            
            # Hiển thị kích thước
            painter.setPen(QtGui.QColor(255, 255, 255))
            painter.setFont(QtGui.QFont("Arial", 12, QtGui.QFont.Bold))
            info_text = f"📏 {rect.width()}×{rect.height()}px"
            painter.drawText(rect.bottomLeft() + QtCore.QPoint(5, -5), info_text)
        
        # Hướng dẫn
        painter.setPen(QtGui.QColor(255, 255, 255))
        painter.setFont(QtGui.QFont("Arial", 16, QtGui.QFont.Bold))
        painter.drawText(30, 50, "🎯 Kéo để chọn vùng click")
        painter.drawText(30, 80, "📱 Giống như chọn vùng chụp ảnh")
        painter.drawText(30, 110, "❌ ESC để hủy")
        
    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.selecting = True
            self.start_point = event.pos()
            self.current_point = event.pos()
            
    def mouseMoveEvent(self, event):
        if self.selecting:
            self.current_point = event.pos()
            self.update()
            
    def mouseReleaseEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton and self.selecting:
            end_point = event.pos()
            
            x1, y1 = self.start_point.x(), self.start_point.y()
            x2, y2 = end_point.x(), end_point.y()
            
            # Đảm bảo vùng đủ lớn
            if abs(x2 - x1) >= 20 and abs(y2 - y1) >= 20:
                self.area_selected.emit(
                    min(x1, x2), min(y1, y2),
                    max(x1, x2), max(y1, y2)
                )
            
            self.close()
            
    def keyPressEvent(self, event):
        if event.key() == QtCore.Qt.Key_Escape:
            self.close()


class ClickerWorker(QtCore.QThread):
    status_changed = QtCore.pyqtSignal(str)
    step_executed = QtCore.pyqtSignal(str, int, int)
    
    def __init__(self, points: List[ClickPoint], infinite_loop: bool):
        super().__init__()
        self.points = points
        self.infinite_loop = infinite_loop
        self.running = True
        
    def stop(self):
        self.running = False
        
    def run(self):
        active_points = [p for p in self.points if p.enabled]
        if not active_points:
            self.status_changed.emit("❌ Không có điểm nào được chọn")
            return
            
        self.status_changed.emit(f"🚀 Bắt đầu với {len(active_points)} điểm")
        
        step_count = 0
        while self.running:
            for point in active_points:
                if not self.running:
                    break
                    
                # Random click trong vùng
                x = random.randint(point.x1, point.x2)
                y = random.randint(point.y1, point.y2)
                
                try:
                    pyautogui.click(x, y)
                    step_count += 1
                    self.step_executed.emit(point.name, x, y)
                    self.status_changed.emit(f"✅ #{step_count}: {point.name} ({x},{y})")
                except Exception as e:
                    self.status_changed.emit(f"❌ Lỗi: {e}")
                    return
                
                # Delay với random
                total_delay = point.delay + random.uniform(0, point.random_delay)
                
                # Sleep với kiểm tra stop
                elapsed = 0
                while elapsed < total_delay and self.running:
                    time.sleep(0.1)
                    elapsed += 0.1
                    
            if not self.infinite_loop:
                break
                
        self.status_changed.emit("⏹️ Đã dừng")


class MobileStyleAutoClicker(QtWidgets.QWidget):
    """AutoClicker style mobile app"""
    
    def __init__(self):
        super().__init__()
        self.points: List[ClickPoint] = []
        self.worker: Optional[ClickerWorker] = None
        self.setup_ui()
        self.setup_hotkey()
        
    def setup_ui(self):
        self.setWindowTitle("📱 AutoClicker - Mobile Style")
        self.setFixedSize(400, 700)
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        
        layout = QtWidgets.QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Header
        header = QtWidgets.QLabel("🎯 AutoClicker Pro")
        header.setAlignment(QtCore.Qt.AlignCenter)
        header.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #343a40;
            padding: 15px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                        stop:0 #e3f2fd, stop:1 #bbdefb);
            border-radius: 10px;
            margin-bottom: 10px;
        """)
        layout.addWidget(header)
        
        # Điểm click
        points_group = QtWidgets.QGroupBox("📍 CÁC ĐIỂM CLICK")
        points_layout = QtWidgets.QVBoxLayout(points_group)
        
        # Scroll area cho danh sách điểm
        scroll = QtWidgets.QScrollArea()
        self.points_widget = QtWidgets.QWidget()
        self.points_layout = QtWidgets.QVBoxLayout(self.points_widget)
        scroll.setWidget(self.points_widget)
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(200)
        
        points_layout.addWidget(scroll)
        
        # Nút thêm điểm
        self.add_point_btn = QtWidgets.QPushButton("➕ Thêm điểm click")
        self.add_point_btn.setStyleSheet("background-color: #28a745;")
        self.add_point_btn.clicked.connect(self.add_point)
        points_layout.addWidget(self.add_point_btn)
        
        layout.addWidget(points_group)
        
        # Cài đặt
        settings_group = QtWidgets.QGroupBox("⚙️ CÀI ĐẶT")
        settings_layout = QtWidgets.QVBoxLayout(settings_group)
        
        # Loop
        self.infinite_cb = QtWidgets.QCheckBox("🔄 Lặp vô hạn")
        self.infinite_cb.setChecked(True)
        self.infinite_cb.setStyleSheet("font-size: 14px; padding: 5px;")
        settings_layout.addWidget(self.infinite_cb)
        
        # Số lần
        count_layout = QtWidgets.QHBoxLayout()
        count_layout.addWidget(QtWidgets.QLabel("🔢 Số lần lặp:"))
        self.count_spin = QtWidgets.QSpinBox()
        self.count_spin.setRange(1, 9999)
        self.count_spin.setValue(10)
        self.count_spin.setEnabled(False)
        count_layout.addWidget(self.count_spin)
        settings_layout.addLayout(count_layout)
        
        self.infinite_cb.toggled.connect(lambda x: self.count_spin.setEnabled(not x))
        
        layout.addWidget(settings_group)
        
        # Điều khiển
        control_group = QtWidgets.QGroupBox("🎮 ĐIỀU KHIỂN")
        control_layout = QtWidgets.QVBoxLayout(control_group)
        
        self.start_btn = QtWidgets.QPushButton("▶️ BẮT ĐẦU")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                font-size: 16px;
                padding: 15px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.start_btn.clicked.connect(self.start_clicking)
        
        self.stop_btn = QtWidgets.QPushButton("⏹️ DỪNG")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                font-size: 16px;
                padding: 15px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_clicking)
        self.stop_btn.setEnabled(False)
        
        hotkey_label = QtWidgets.QLabel("⌨️ Phím tắt: F8")
        hotkey_label.setAlignment(QtCore.Qt.AlignCenter)
        hotkey_label.setStyleSheet("color: #6c757d; font-style: italic; margin: 5px;")
        
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)
        control_layout.addWidget(hotkey_label)
        
        layout.addWidget(control_group)
        
        # Status
        status_group = QtWidgets.QGroupBox("📊 TRẠNG THÁI")
        status_layout = QtWidgets.QVBoxLayout(status_group)
        
        self.status_label = QtWidgets.QLabel("⏸️ Sẵn sàng")
        self.status_label.setStyleSheet("""
            padding: 10px;
            background-color: white;
            border: 1px solid #dee2e6;
            border-radius: 6px;
            font-family: 'Consolas', monospace;
        """)
        self.status_label.setWordWrap(True)
        
        status_layout.addWidget(self.status_label)
        layout.addWidget(status_group)
        
        # File buttons
        file_layout = QtWidgets.QHBoxLayout()
        
        save_btn = QtWidgets.QPushButton("💾 Lưu")
        save_btn.clicked.connect(self.save_config)
        
        load_btn = QtWidgets.QPushButton("📂 Mở")
        load_btn.clicked.connect(self.load_config)
        
        file_layout.addWidget(save_btn)
        file_layout.addWidget(load_btn)
        
        layout.addLayout(file_layout)
        
        # Load config
        self.load_config()
        
    def setup_hotkey(self):
        """Setup F8 hotkey"""
        def on_press(key):
            if hasattr(key, 'name') and key.name == 'f8':
                QtCore.QMetaObject.invokeMethod(self, 'toggle_clicking', QtCore.Qt.QueuedConnection)
                
        self.listener = keyboard.Listener(on_press=on_press, daemon=True)
        self.listener.start()
        
    @QtCore.pyqtSlot()
    def toggle_clicking(self):
        if self.worker and self.worker.isRunning():
            self.stop_clicking()
        else:
            self.start_clicking()
            
    def add_point(self):
        """Thêm điểm click mới"""
        dialog = PointDialog(self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            point = dialog.get_point()
            self.points.append(point)
            self.refresh_points_display()
            
    def refresh_points_display(self):
        """Cập nhật hiển thị danh sách điểm"""
        # Clear layout
        for i in reversed(range(self.points_layout.count())): 
            self.points_layout.itemAt(i).widget().setParent(None)
            
        # Add points
        for i, point in enumerate(self.points):
            point_widget = self.create_point_widget(i, point)
            self.points_layout.addWidget(point_widget)
            
    def create_point_widget(self, index: int, point: ClickPoint):
        """Tạo widget hiển thị một điểm"""
        widget = QtWidgets.QFrame()
        widget.setFrameStyle(QtWidgets.QFrame.StyledPanel)
        widget.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                margin: 2px;
            }
        """)
        
        layout = QtWidgets.QHBoxLayout(widget)
        
        # Checkbox
        checkbox = QtWidgets.QCheckBox()
        checkbox.setChecked(point.enabled)
        checkbox.stateChanged.connect(lambda state, i=index: self.toggle_point(i, state))
        
        # Info
        info_label = QtWidgets.QLabel(f"📍 {point.name}\n📏 ({point.x1},{point.y1}) - ({point.x2},{point.y2})\n⏱️ {point.delay}s + 0-{point.random_delay}s")
        info_label.setStyleSheet("font-size: 11px; color: #495057;")
        
        # Buttons
        edit_btn = QtWidgets.QPushButton("✏️")
        edit_btn.setFixedSize(30, 30)
        edit_btn.clicked.connect(lambda: self.edit_point(index))
        
        delete_btn = QtWidgets.QPushButton("🗑️")
        delete_btn.setFixedSize(30, 30)
        delete_btn.setStyleSheet("QPushButton { background-color: #dc3545; }")
        delete_btn.clicked.connect(lambda: self.delete_point(index))
        
        layout.addWidget(checkbox)
        layout.addWidget(info_label)
        layout.addStretch()
        layout.addWidget(edit_btn)
        layout.addWidget(delete_btn)
        
        return widget
        
    def toggle_point(self, index: int, state: int):
        if 0 <= index < len(self.points):
            self.points[index].enabled = (state == QtCore.Qt.Checked)
            
    def edit_point(self, index: int):
        if 0 <= index < len(self.points):
            dialog = PointDialog(self, self.points[index])
            if dialog.exec_() == QtWidgets.QDialog.Accepted:
                self.points[index] = dialog.get_point()
                self.refresh_points_display()
                
    def delete_point(self, index: int):
        if 0 <= index < len(self.points):
            reply = QtWidgets.QMessageBox.question(
                self, "Xác nhận", "Xóa điểm này?",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
            )
            if reply == QtWidgets.QMessageBox.Yes:
                del self.points[index]
                self.refresh_points_display()
                
    def start_clicking(self):
        if not self.points:
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Chưa có điểm click nào!")
            return
            
        active_points = [p for p in self.points if p.enabled]
        if not active_points:
            QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Chưa có điểm nào được kích hoạt!")
            return
            
        self.worker = ClickerWorker(self.points, self.infinite_cb.isChecked())
        self.worker.status_changed.connect(self.update_status)
        self.worker.step_executed.connect(self.on_step_executed)
        self.worker.finished.connect(self.on_finished)
        
        self.worker.start()
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
    def stop_clicking(self):
        if self.worker:
            self.worker.stop()
            
    def on_finished(self):
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
    def update_status(self, message: str):
        self.status_label.setText(message)
        
    def on_step_executed(self, name: str, x: int, y: int):
        # Có thể thêm hiệu ứng visual ở đây
        pass
        
    def save_config(self):
        data = {
            'points': [asdict(p) for p in self.points],
            'infinite': self.infinite_cb.isChecked()
        }
        
        try:
            with open('mobile_clicker_config.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã lưu cấu hình!")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi lưu file: {e}")
            
    def load_config(self):
        try:
            with open('mobile_clicker_config.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            self.points = [ClickPoint(**p) for p in data.get('points', [])]
            self.infinite_cb.setChecked(data.get('infinite', True))
            self.refresh_points_display()
            
        except FileNotFoundError:
            pass
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Lỗi", f"Lỗi tải file: {e}")


class PointDialog(QtWidgets.QDialog):
    """Dialog cấu hình điểm click"""
    
    def __init__(self, parent=None, point: ClickPoint = None):
        super().__init__(parent)
        self.point = point or ClickPoint("", 0, 0, 0, 0, 1.0, 1.0)
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("📍 Cấu hình điểm click")
        self.setFixedSize(400, 300)
        
        layout = QtWidgets.QVBoxLayout(self)
        
        # Tên
        layout.addWidget(QtWidgets.QLabel("📝 Tên điểm:"))
        self.name_edit = QtWidgets.QLineEdit(self.point.name)
        self.name_edit.setPlaceholderText("VD: Click nút Menu")
        layout.addWidget(self.name_edit)
        
        # Vùng
        layout.addWidget(QtWidgets.QLabel("🎯 Vùng click:"))
        self.area_label = QtWidgets.QLabel()
        self.update_area_label()
        layout.addWidget(self.area_label)
        
        self.select_btn = QtWidgets.QPushButton("📸 Chọn vùng trên màn hình")
        self.select_btn.setStyleSheet("background-color: #17a2b8; padding: 10px;")
        self.select_btn.clicked.connect(self.select_area)
        layout.addWidget(self.select_btn)
        
        # Thời gian
        time_group = QtWidgets.QGroupBox("⏱️ Thời gian")
        time_layout = QtWidgets.QFormLayout(time_group)
        
        self.delay_spin = QtWidgets.QDoubleSpinBox()
        self.delay_spin.setRange(0.1, 60.0)
        self.delay_spin.setDecimals(1)
        self.delay_spin.setSuffix(" giây")
        self.delay_spin.setValue(self.point.delay)
        
        self.random_spin = QtWidgets.QDoubleSpinBox()
        self.random_spin.setRange(0.0, 10.0)
        self.random_spin.setDecimals(1)
        self.random_spin.setSuffix(" giây")
        self.random_spin.setValue(self.point.random_delay)
        
        time_layout.addRow("Delay cơ bản:", self.delay_spin)
        time_layout.addRow("Random thêm (0 đến):", self.random_spin)
        
        layout.addWidget(time_group)
        
        # Buttons
        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def update_area_label(self):
        if self.point.x1 or self.point.y1 or self.point.x2 or self.point.y2:
            w = abs(self.point.x2 - self.point.x1)
            h = abs(self.point.y2 - self.point.y1)
            self.area_label.setText(f"✅ ({self.point.x1},{self.point.y1}) → ({self.point.x2},{self.point.y2})\n📏 Kích thước: {w}×{h}px")
            self.area_label.setStyleSheet("color: green; background: #d4edda; padding: 8px; border-radius: 4px;")
        else:
            self.area_label.setText("❌ Chưa chọn vùng")
            self.area_label.setStyleSheet("color: red; background: #f8d7da; padding: 8px; border-radius: 4px;")
            
    def select_area(self):
        # Ẩn dialog và main window hoàn toàn
        self.hide()
        if self.parent():
            self.parent().hide()
        
        # Delay để UI có thời gian ẩn hoàn toàn
        QtCore.QTimer.singleShot(300, self.start_selecting)
        
    def start_selecting(self):
        """Bắt đầu chọn vùng sau khi ẩn UI"""
        self.selector = AreaSelector()
        self.selector.area_selected.connect(self.on_area_selected)
        self.selector.showFullScreen()
        
    def on_area_selected(self, x1, y1, x2, y2):
        self.point.x1 = x1
        self.point.y1 = y1
        self.point.x2 = x2
        self.point.y2 = y2
        self.update_area_label()
        
        # Hiển thị lại dialog và main window
        if self.parent():
            self.parent().show()
        self.show()
        
    def get_point(self) -> ClickPoint:
        self.point.name = self.name_edit.text() or f"Điểm {random.randint(1, 999)}"
        self.point.delay = self.delay_spin.value()
        self.point.random_delay = self.random_spin.value()
        return self.point


def main():
    app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("Mobile AutoClicker")
    
    window = MobileStyleAutoClicker()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()