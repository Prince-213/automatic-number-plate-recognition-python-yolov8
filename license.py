import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QLabel, QPushButton, QFileDialog, 
                            QTextEdit, QFrame, QGridLayout, QDialog, QLineEdit,
                            QRadioButton, QButtonGroup, QMessageBox, QScrollArea,
                            QTableWidget, QTableWidgetItem, QHeaderView, QSplitter,
                            QGraphicsDropShadowEffect, QProgressBar, QGraphicsBlurEffect)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve, QRect
from PyQt5.QtGui import (QPixmap, QFont, QIcon, QPalette, QColor, QPainter, QBrush, 
                        QLinearGradient, QRadialGradient, QImage, QFontDatabase)
from PIL import Image, ImageTk
import numpy as np
from ultralytics import YOLO
import supervision as sv
import easyocr

class ModernButton(QPushButton):
    def __init__(self, text, icon=None, primary=False, danger=False, success=False):
        super().__init__(text)
        self.setMinimumHeight(48)
        self.setFont(QFont("Segoe UI", 11, QFont.Medium))
        self.setCursor(Qt.PointingHandCursor)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)
        
        if primary:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #667eea, stop:1 #764ba2);
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 14px 28px;
                    font-weight: 600;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #7c8df0, stop:1 #8a5fb8);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #5a6fd8, stop:1 #6a4190);
                }
                QPushButton:disabled {
                    background: #E5E7EB;
                    color: #9CA3AF;
                }
            """)
        elif danger:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ff6b6b, stop:1 #ee5a52);
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 14px 28px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ff7979, stop:1 #f56565);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #e55656, stop:1 #dc3545);
                }
            """)
        elif success:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #51cf66, stop:1 #40c057);
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 14px 28px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #69db7c, stop:1 #51cf66);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #37b24d, stop:1 #2f9e44);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #FFFFFF, stop:1 #F8F9FA);
                    color: #495057;
                    border: 2px solid #E9ECEF;
                    border-radius: 12px;
                    padding: 14px 28px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #F8F9FA, stop:1 #E9ECEF);
                    border-color: #DEE2E6;
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #E9ECEF, stop:1 #DEE2E6);
                }
            """)

class ModernCard(QFrame):
    def __init__(self, blur_radius=15):
        super().__init__()
        self.setFrameStyle(QFrame.NoFrame)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur_radius)
        shadow.setOffset(0, 5)
        shadow.setColor(QColor(0, 0, 0, 20))
        self.setGraphicsEffect(shadow)
        
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 240), 
                    stop:1 rgba(248, 249, 250, 220));
                border: 1px solid rgba(233, 236, 239, 180);
                border-radius: 16px;
            }
        """)

class StatusCard(QFrame):
    def __init__(self, status_type="info"):
        super().__init__()
        self.setFrameStyle(QFrame.NoFrame)
        
        # Add subtle shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setOffset(0, 2)
        shadow.setColor(QColor(0, 0, 0, 15))
        self.setGraphicsEffect(shadow)
        
        if status_type == "danger":
            self.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 rgba(255, 235, 238, 240), 
                        stop:1 rgba(255, 205, 210, 200));
                    border: 1px solid rgba(244, 67, 54, 100);
                    border-left: 4px solid #f44336;
                    border-radius: 12px;
                }
            """)
        elif status_type == "success":
            self.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 rgba(232, 245, 233, 240), 
                        stop:1 rgba(200, 230, 201, 200));
                    border: 1px solid rgba(76, 175, 80, 100);
                    border-left: 4px solid #4caf50;
                    border-radius: 12px;
                }
            """)
        elif status_type == "warning":
            self.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 rgba(255, 248, 225, 240), 
                        stop:1 rgba(255, 236, 179, 200));
                    border: 1px solid rgba(255, 193, 7, 100);
                    border-left: 4px solid #ffc107;
                    border-radius: 12px;
                }
            """)
        else:  # info
            self.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 rgba(227, 242, 253, 240), 
                        stop:1 rgba(187, 222, 251, 200));
                    border: 1px solid rgba(33, 150, 243, 100);
                    border-left: 4px solid #2196f3;
                    border-radius: 12px;
                }
            """)

class DetectionWorker(QThread):
    finished = pyqtSignal(object, list)
    progress = pyqtSignal(int)
    
    def __init__(self, image_path, model, reader):
        super().__init__()
        self.image_path = image_path
        self.model = model
        self.reader = reader
    
    def run(self):
        self.progress.emit(20)
        
        # Load and prepare image
        image = Image.open(self.image_path).convert("RGB")
        self.progress.emit(40)
        
        result = self.model.predict(image, conf=0.25)[0]
        detections = sv.Detections.from_ultralytics(result)
        self.progress.emit(60)
        
        # Read text for each box
        plate_info = []
        labels = []
        
        for i, box in enumerate(detections.xyxy):
            x1, y1, x2, y2 = map(int, box)
            cropped = image.crop((x1, y1, x2, y2))
            cropped_np = np.array(cropped)
            
            # OCR processing
            ocr_result = self.reader.readtext(cropped_np)
            plate_text = "NoText"
            
            if ocr_result:
                ocr_result.sort(key=lambda x: x[2], reverse=True)
                plate_text = ocr_result[0][1].strip().upper()
            
            plate_info.append({
                "plate": plate_text,
                "coordinates": (x1, y1, x2, y2)
            })
            labels.append(plate_text)
            
            # Update progress
            progress_val = 60 + (i + 1) * 20 // len(detections.xyxy)
            self.progress.emit(progress_val)
        
        self.progress.emit(80)
        
        # Update labels in detections
        detections.data['class_name'] = labels
        
        # Annotate using Supervision with better styling
        annotated_image = image.copy()
        box_annotator = sv.BoxCornerAnnotator(
            color=sv.Color.from_hex("#667eea"),
            thickness=3,
            corner_length=20
        )
        label_annotator = sv.LabelAnnotator(
            text_color=sv.Color.WHITE, 
            color=sv.Color.from_hex("#667eea"),
            text_thickness=2,
            text_scale=0.7
        )
        
        annotated_image = box_annotator.annotate(annotated_image, detections)
        annotated_image = label_annotator.annotate(annotated_image, detections)
        
        self.progress.emit(100)
        self.finished.emit(annotated_image, plate_info)

class WelcomeScreen(QWidget):
    start_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        # Set gradient background
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #667eea, stop:0.3 #764ba2, stop:0.7 #f093fb, stop:1 #f5576c);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(40)
        
        # Main card
        main_card = ModernCard()
        main_card.setFixedSize(520, 650)
        card_layout = QVBoxLayout(main_card)
        card_layout.setContentsMargins(50, 50, 50, 50)
        card_layout.setSpacing(30)
        card_layout.setAlignment(Qt.AlignCenter)
        
        # Logo container
        logo_container = QFrame()
        logo_container.setFixedSize(130, 130)
        logo_container.setStyleSheet("""
            QFrame {
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    stop:0 #667eea, stop:0.7 #764ba2, stop:1 #4c63d2);
                border-radius: 65px;
                border: 4px solid rgba(255, 255, 255, 200);
            }
        """)
        
        # Add glow effect to logo
        logo_glow = QGraphicsDropShadowEffect()
        logo_glow.setBlurRadius(25)
        logo_glow.setOffset(0, 0)
        logo_glow.setColor(QColor(102, 126, 234, 120))
        logo_container.setGraphicsEffect(logo_glow)
        
        logo_layout = QVBoxLayout(logo_container)
        logo_icon = QLabel("🚗")
        logo_icon.setAlignment(Qt.AlignCenter)
        logo_icon.setFont(QFont("Segoe UI Emoji", 52))
        logo_layout.addWidget(logo_icon)
        
        card_layout.addWidget(logo_container, alignment=Qt.AlignCenter)
        
        # Title
        title = QLabel("VerifyTrack")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 38, QFont.Bold))
        title.setStyleSheet("""
            color: #2c3e50;
            margin: 0px 0;
        """)
        card_layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("AI-Powered License Plate Detection")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 16, QFont.Medium))
        subtitle.setStyleSheet("""
            color: #5d6d7e;
            margin-bottom: 5px;
        """)
        card_layout.addWidget(subtitle)
        
        # Description
        description = QLabel(
            "Advanced computer vision technology for automatic\n"
            "license plate recognition and offender database\n"
            "verification in real-time."
        )
        description.setAlignment(Qt.AlignCenter)
        description.setFont(QFont("Segoe UI", 13))
        description.setStyleSheet("""
            color: #34495e;
            line-height: 1.6;
            margin: 0px 0;
        """)
        card_layout.addWidget(description)
        
        # Features list
        features_frame = QFrame()
        features_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 100), 
                    stop:1 rgba(248, 249, 250, 80));
                border-radius: 12px;
                padding: 15px;
            }
        """)
        features_layout = QVBoxLayout(features_frame)
        features_layout.setSpacing(10)
        
        features = [
            "🔍 Real-time plate detection",
            "🤖 AI-powered text recognition", 
            "📊 Instant database verification",
            "⚡ Lightning-fast processing"
        ]
        
        for feature in features:
            feature_label = QLabel(feature)
            feature_label.setFont(QFont("Segoe UI", 12, QFont.Medium))
            feature_label.setStyleSheet("color: #2c3e50; margin: 3px 0;")
            features_layout.addWidget(feature_label)
        
        card_layout.addWidget(features_frame)
        
        # Start button
        start_btn = ModernButton("🚀 Get Started", primary=True)
        start_btn.setFixedSize(220, 60)
        start_btn.setFont(QFont("Segoe UI", 14, QFont.DemiBold))
        start_btn.clicked.connect(self.start_clicked.emit)
        card_layout.addWidget(start_btn, alignment=Qt.AlignCenter)
        
        layout.addWidget(main_card, alignment=Qt.AlignCenter)
        self.setLayout(layout)

class AddPlateDialog(QDialog):
    def __init__(self, plates, parent=None):
        super().__init__(parent)
        self.plates = plates
        self.result_data = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Add to Offender Database")
        self.setFixedSize(520, 680)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(25)
        
        # Header
        header_card = ModernCard()
        header_layout = QVBoxLayout(header_card)
        header_layout.setContentsMargins(25, 20, 25, 20)
        
        title = QLabel("Add Plate to Database")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 8px;")
        
        subtitle = QLabel("Register a new offender in the system")
        subtitle.setFont(QFont("Segoe UI", 13))
        subtitle.setStyleSheet("color: #5d6d7e;")
        
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        layout.addWidget(header_card)
        
        # Plate selection card
        plate_card = ModernCard()
        plate_layout = QVBoxLayout(plate_card)
        plate_layout.setContentsMargins(25, 20, 25, 20)
        
        plate_title = QLabel("📋 Select License Plate")
        plate_title.setFont(QFont("Segoe UI", 15, QFont.DemiBold))
        plate_title.setStyleSheet("color: #2c3e50; margin-bottom: 12px;")
        plate_layout.addWidget(plate_title)
        
        self.plate_group = QButtonGroup()
        for i, plate in enumerate(self.plates):
            radio = QRadioButton(plate)
            radio.setFont(QFont("Segoe UI", 12, QFont.Medium))
            radio.setStyleSheet("""
                QRadioButton {
                    color: #2c3e50;
                    spacing: 10px;
                    padding: 10px;
                    background: rgba(255, 255, 255, 100);
                    border-radius: 8px;
                    margin: 2px 0;
                }
                QRadioButton:hover {
                    background: rgba(102, 126, 234, 50);
                }
                QRadioButton::indicator {
                    width: 20px;
                    height: 20px;
                }
                QRadioButton::indicator:unchecked {
                    border: 3px solid #bdc3c7;
                    border-radius: 10px;
                    background: white;
                }
                QRadioButton::indicator:checked {
                    border: 3px solid #667eea;
                    border-radius: 10px;
                    background: #667eea;
                }
            """)
            if i == 0:
                radio.setChecked(True)
            self.plate_group.addButton(radio, i)
            plate_layout.addWidget(radio)
        
        layout.addWidget(plate_card)
        
        # Status selection card
        status_card = ModernCard()
        status_layout = QVBoxLayout(status_card)
        status_layout.setContentsMargins(25, 20, 25, 20)
        
        status_title = QLabel("⚠️ Offender Status")
        status_title.setFont(QFont("Segoe UI", 15, QFont.DemiBold))
        status_title.setStyleSheet("color: #2c3e50; margin-bottom: 12px;")
        status_layout.addWidget(status_title)
        
        self.status_group = QButtonGroup()
        statuses = ["Wanted", "Suspended", "Stolen", "Expired"]
        status_colors = ["#e74c3c", "#f39c12", "#9b59b6", "#95a5a6"]
        
        for i, (status, color) in enumerate(zip(statuses, status_colors)):
            radio = QRadioButton(status)
            radio.setFont(QFont("Segoe UI", 12, QFont.Medium))
            radio.setStyleSheet(f"""
                QRadioButton {{
                    color: #2c3e50;
                    spacing: 10px;
                    padding: 10px;
                    background: rgba(255, 255, 255, 100);
                    border-radius: 8px;
                    margin: 2px 0;
                }}
                QRadioButton:hover {{
                    background: rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 50);
                }}
                QRadioButton::indicator {{
                    width: 20px;
                    height: 20px;
                }}
                QRadioButton::indicator:unchecked {{
                    border: 3px solid #bdc3c7;
                    border-radius: 10px;
                    background: white;
                }}
                QRadioButton::indicator:checked {{
                    border: 3px solid {color};
                    border-radius: 10px;
                    background: {color};
                }}
            """)
            if i == 0:
                radio.setChecked(True)
            self.status_group.addButton(radio, i)
            status_layout.addWidget(radio)
        
        layout.addWidget(status_card)
        
        # Offense description card
        offense_card = ModernCard()
        offense_layout = QVBoxLayout(offense_card)
        offense_layout.setContentsMargins(25, 20, 25, 20)
        
        offense_title = QLabel("📝 Offense Description")
        offense_title.setFont(QFont("Segoe UI", 15, QFont.DemiBold))
        offense_title.setStyleSheet("color: #2c3e50; margin-bottom: 12px;")
        offense_layout.addWidget(offense_title)
        
        self.offense_input = QLineEdit()
        self.offense_input.setPlaceholderText("Enter detailed offense information...")
        self.offense_input.setFont(QFont("Segoe UI", 12))
        self.offense_input.setStyleSheet("""
            QLineEdit {
                padding: 16px;
                border: 2px solid #bdc3c7;
                border-radius: 12px;
                background: white;
                font-size: 12px;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border-color: #667eea;
                background: #fefefe;
            }
            QLineEdit::placeholder {
                color: #95a5a6;
            }
        """)
        offense_layout.addWidget(self.offense_input)
        
        layout.addWidget(offense_card)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        cancel_btn = ModernButton("❌ Cancel")
        cancel_btn.clicked.connect(self.reject)
        
        save_btn = ModernButton("✅ Add to Database", primary=True)
        save_btn.clicked.connect(self.save_plate)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def save_plate(self):
        if not self.offense_input.text().strip():
            msg = QMessageBox(self)
            msg.setWindowTitle("Missing Information")
            msg.setText("Please enter an offense description.")
            msg.setIcon(QMessageBox.Warning)
            msg.setStyleSheet("""
                QMessageBox {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #ffffff, stop:1 #f8f9fa);
                    color: #2c3e50;
                    border-radius: 12px;
                }
                QMessageBox QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #667eea, stop:1 #764ba2);
                    color: white;
                    border: none;
                    padding: 12px 24px;
                    border-radius: 8px;
                    font-weight: 600;
                    min-width: 100px;
                }
                QMessageBox QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #7c8df0, stop:1 #8a5fb8);
                }
            """)
            msg.exec_()
            return
        
        plate_id = self.plate_group.checkedId()
        status_id = self.status_group.checkedId()
        
        statuses = ["Wanted", "Suspended", "Stolen", "Expired"]
        
        self.result_data = {
            "plate": self.plates[plate_id],
            "status": statuses[status_id],
            "offense": self.offense_input.text().strip()
        }
        
        self.accept()

class DatabaseDialog(QDialog):
    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.database = database
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Offender Database")
        self.setFixedSize(850, 650)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header
        header_card = ModernCard()
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(25, 20, 25, 20)
        
        title = QLabel("📊 Offender Database")
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        
        count_label = QLabel(f"{len(self.database)} records")
        count_label.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
        count_label.setStyleSheet("""
            color: white;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #667eea, stop:1 #764ba2);
            padding: 8px 16px;
            border-radius: 15px;
        """)
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(count_label)
        
        layout.addWidget(header_card)
        
        # Table card
        table_card = ModernCard()
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(0, 0, 0, 0)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["License Plate", "Status", "Offense"])
        
        # Enhanced table styling
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #dee2e6;
                background-color: transparent;
                border: none;
                border-radius: 12px;
                font-family: 'Segoe UI';
                font-size: 12px;
                selection-background-color: rgba(102, 126, 234, 100);
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
                padding: 16px;
                border: none;
                font-weight: 600;
                font-size: 13px;
            }
            QHeaderView::section:first {
                border-top-left-radius: 12px;
            }
            QHeaderView::section:last {
                border-top-right-radius: 12px;
            }
            QTableWidget::item {
                padding: 16px;
                border-bottom: 1px solid #f1f3f4;
                color: #2c3e50;
            }
            QTableWidget::item:selected {
                background-color: rgba(102, 126, 234, 80);
                color: #2c3e50;
            }
        """)
        
        # Populate table
        self.table.setRowCount(len(self.database))
        for row, (plate, data) in enumerate(self.database.items()):
            # Plate number
            plate_item = QTableWidgetItem(plate)
            plate_item.setFont(QFont("Segoe UI", 12, QFont.Bold))
            self.table.setItem(row, 0, plate_item)
            
            # Status with color coding
            status_item = QTableWidgetItem(data["status"])
            status_item.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
            
            # Color code status
            if data["status"] == "Wanted":
                status_item.setForeground(QColor("#e74c3c"))
            elif data["status"] == "Suspended":
                status_item.setForeground(QColor("#f39c12"))
            elif data["status"] == "Stolen":
                status_item.setForeground(QColor("#9b59b6"))
            else:
                status_item.setForeground(QColor("#95a5a6"))
            
            self.table.setItem(row, 1, status_item)
            
            # Offense
            offense_item = QTableWidgetItem(data["offense"])
            offense_item.setFont(QFont("Segoe UI", 11))
            self.table.setItem(row, 2, offense_item)
        
        # Adjust column widths
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        
        # Set row height
        self.table.verticalHeader().setDefaultSectionSize(55)
        self.table.verticalHeader().setVisible(False)
        
        table_layout.addWidget(self.table)
        layout.addWidget(table_card)
        
        # Close button
        close_btn = ModernButton("✅ Close", primary=True)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignRight)
        
        self.setLayout(layout)

class LicensePlateApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.offender_db = {
            "ABC123": {"status": "Wanted", "offense": "Speeding (50km/h over limit)"},
            "413-SUA": {"status": "Suspended", "offense": "DUI"},
            "DEF456": {"status": "Stolen", "offense": "Vehicle theft"},
            "GHI789": {"status": "Expired", "offense": "Registration 2 years overdue"},
            "JKL012": {"status": "Wanted", "offense": "Hit and run"}
        }
        
        # Load model and OCR reader
        try:
            self.model = YOLO('./license.pt')
            self.reader = easyocr.Reader(['en'])
        except:
            QMessageBox.critical(self, "Error", "Could not load YOLO model or EasyOCR. Please check your installation.")
            sys.exit(1)
        
        self.current_results = []
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("VerifyTrack - License Plate Detection System")
        self.setGeometry(100, 100, 1450, 950)
        
        # Set application style with gradient background
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f8f9fa, stop:0.5 #e9ecef, stop:1 #dee2e6);
            }
        """)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Show welcome screen first
        self.show_welcome_screen()
    
    def show_welcome_screen(self):
        self.welcome_screen = WelcomeScreen()
        self.welcome_screen.start_clicked.connect(self.show_main_interface)
        self.setCentralWidget(self.welcome_screen)
    
    def show_main_interface(self):
        # Create main widget
        main_widget = QWidget()
        main_widget.setStyleSheet("""
            QWidget {
                background: transparent;
            }
        """)
        
        # Create main layout
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(20)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Content area
        content_splitter = QSplitter(Qt.Horizontal)
        content_splitter.setStyleSheet("""
            QSplitter::handle {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(102, 126, 234, 100), 
                    stop:1 rgba(118, 75, 162, 100));
                width: 3px;
                border-radius: 1px;
            }
            QSplitter::handle:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(102, 126, 234, 150), 
                    stop:1 rgba(118, 75, 162, 150));
            }
        """)
        
        # Left panel (controls and results)
        left_panel = self.create_left_panel()
        left_panel.setMaximumWidth(420)
        
        # Right panel (image display)
        right_panel = self.create_right_panel()
        
        content_splitter.addWidget(left_panel)
        content_splitter.addWidget(right_panel)
        content_splitter.setSizes([420, 1030])
        
        main_layout.addWidget(content_splitter)
        
        self.setCentralWidget(main_widget)
    
    def create_header(self):
        header = ModernCard()
        header.setFixedHeight(85)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(30, 0, 30, 0)
        
        # Logo and title section
        logo_section = QHBoxLayout()
        logo_section.setSpacing(18)
        
        # Logo container
        logo_container = QFrame()
        logo_container.setFixedSize(55, 55)
        logo_container.setStyleSheet("""
            QFrame {
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 27px;
                border: 3px solid rgba(255, 255, 255, 150);
            }
        """)
        
        # Add glow effect
        logo_glow = QGraphicsDropShadowEffect()
        logo_glow.setBlurRadius(15)
        logo_glow.setOffset(0, 0)
        logo_glow.setColor(QColor(102, 126, 234, 100))
        logo_container.setGraphicsEffect(logo_glow)
        
        logo_layout = QVBoxLayout(logo_container)
        logo_icon = QLabel("🚗")
        logo_icon.setAlignment(Qt.AlignCenter)
        logo_icon.setFont(QFont("Segoe UI Emoji", 22))
        logo_layout.addWidget(logo_icon)
        
        # Title section
        title_section = QVBoxLayout()
        title_section.setSpacing(2)
        
        title_label = QLabel("VerifyTrack")
        title_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50;")
        
        subtitle_label = QLabel("License Plate Detection System")
        subtitle_label.setFont(QFont("Segoe UI", 12))
        subtitle_label.setStyleSheet("color: #5d6d7e;")
        
        title_section.addWidget(title_label)
        title_section.addWidget(subtitle_label)
        
        logo_section.addWidget(logo_container)
        logo_section.addLayout(title_section)
        
        # Status indicator
        status_indicator = QLabel("● ONLINE")
        status_indicator.setFont(QFont("Segoe UI", 11, QFont.Bold))
        status_indicator.setStyleSheet("""
            color: #27ae60;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(39, 174, 96, 50), 
                stop:1 rgba(39, 174, 96, 30));
            padding: 8px 16px;
            border-radius: 15px;
            border: 2px solid rgba(39, 174, 96, 100);
        """)
        
        layout.addLayout(logo_section)
        layout.addStretch()
        layout.addWidget(status_indicator)
        
        return header
    
    def create_left_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(20)
        
        # Controls card
        controls_card = ModernCard()
        controls_layout = QVBoxLayout(controls_card)
        controls_layout.setContentsMargins(25, 25, 25, 25)
        controls_layout.setSpacing(20)
        
        # Title with icon
        controls_header = QHBoxLayout()
        controls_icon = QLabel("⚙️")
        controls_icon.setFont(QFont("Segoe UI Emoji", 18))
        
        controls_title = QLabel("Controls")
        controls_title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        controls_title.setStyleSheet("color: #2c3e50;")
        
        controls_header.addWidget(controls_icon)
        controls_header.addWidget(controls_title)
        controls_header.addStretch()
        
        controls_layout.addLayout(controls_header)
        
        # Upload button
        self.upload_btn = ModernButton("📁 Upload Image", primary=True)
        self.upload_btn.clicked.connect(self.upload_image)
        controls_layout.addWidget(self.upload_btn)
        
        # Progress bar (initially hidden)
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 10px;
                background-color: #ecf0f1;
                height: 12px;
                text-align: center;
                font-weight: bold;
                color: #2c3e50;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 10px;
            }
        """)
        controls_layout.addWidget(self.progress_bar)
        
        # Add to database button
        self.add_btn = ModernButton("➕ Add to Database", success=True)
        self.add_btn.clicked.connect(self.add_to_database)
        self.add_btn.setEnabled(False)
        controls_layout.addWidget(self.add_btn)
        
        # View database button
        self.view_btn = ModernButton("📊 View Database")
        self.view_btn.clicked.connect(self.view_database)
        controls_layout.addWidget(self.view_btn)
        
        layout.addWidget(controls_card)
        
        # Results card
        results_card = ModernCard()
        results_layout = QVBoxLayout(results_card)
        results_layout.setContentsMargins(25, 25, 25, 25)
        
        # Title with icon
        results_header = QHBoxLayout()
        results_icon = QLabel("📋")
        results_icon.setFont(QFont("Segoe UI Emoji", 18))
        
        results_title = QLabel("Detection Results")
        results_title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        results_title.setStyleSheet("color: #2c3e50;")
        
        results_header.addWidget(results_icon)
        results_header.addWidget(results_title)
        results_header.addStretch()
        
        results_layout.addLayout(results_header)
        
        # Results scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ecf0f1, stop:1 #bdc3c7);
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 6px;
                min-height: 25px;
            }
            QScrollBar::handle:vertical:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7c8df0, stop:1 #8a5fb8);
            }
        """)
        
        self.results_widget = QWidget()
        self.results_layout = QVBoxLayout(self.results_widget)
        self.results_layout.setSpacing(12)
        
        # Initial message
        initial_card = StatusCard("info")
        initial_layout = QVBoxLayout(initial_card)
        initial_layout.setContentsMargins(18, 18, 18, 18)
        
        initial_label = QLabel("🔍 No detections yet")
        initial_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        initial_label.setStyleSheet("color: #2c3e50;")
        
        initial_desc = QLabel("Upload an image to start detecting license plates")
        initial_desc.setFont(QFont("Segoe UI", 11))
        initial_desc.setStyleSheet("color: #5d6d7e;")
        
        initial_layout.addWidget(initial_label)
        initial_layout.addWidget(initial_desc)
        
        self.results_layout.addWidget(initial_card)
        self.results_layout.addStretch()
        
        scroll_area.setWidget(self.results_widget)
        results_layout.addWidget(scroll_area)
        
        layout.addWidget(results_card)
        
        return panel
    
    def create_right_panel(self):
        panel = ModernCard()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Title with icon
        image_header = QHBoxLayout()
        image_icon = QLabel("🖼️")
        image_icon.setFont(QFont("Segoe UI Emoji", 18))
        
        image_title = QLabel("Image Analysis")
        image_title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        image_title.setStyleSheet("color: #2c3e50;")
        
        image_header.addWidget(image_icon)
        image_header.addWidget(image_title)
        image_header.addStretch()
        
        layout.addLayout(image_header)
        
        # Image display area
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                border: 3px dashed #95a5a6;
                border-radius: 20px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 255, 255, 200), 
                    stop:1 rgba(248, 249, 250, 150));
                color: #5d6d7e;
                font-size: 18px;
                font-weight: 500;
            }
        """)
        
        self.image_label.setText("📷\n\nNo image loaded\n\nClick 'Upload Image' to get started with\nlicense plate detection")
        self.image_label.setMinimumHeight(550)
        
        layout.addWidget(self.image_label)
        
        return panel
    
    def upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Image", 
            "", 
            "Image Files (*.jpg *.jpeg *.png *.bmp)"
        )
        
        if not file_path:
            return
        
        # Show loading state
        self.upload_btn.setText("🔄 Processing...")
        self.upload_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # Clear previous results
        self.clear_results()
        
        # Start detection in background thread
        self.worker = DetectionWorker(file_path, self.model, self.reader)
        self.worker.finished.connect(self.on_detection_finished)
        self.worker.progress.connect(self.progress_bar.setValue)
        self.worker.start()
    
    def clear_results(self):
        # Clear all widgets from results layout
        for i in reversed(range(self.results_layout.count())):
            child = self.results_layout.itemAt(i).widget()
            if child:
                child.setParent(None)
    
    def on_detection_finished(self, annotated_image, detections):
        # Reset button and hide progress
        self.upload_btn.setText("📁 Upload Image")
        self.upload_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        # Store results
        self.current_results = detections
        
        # Enable add button if we found readable plates
        readable_plates = [d for d in detections if d["plate"] != "NoText"]
        self.add_btn.setEnabled(len(readable_plates) > 0)
        
        # Display image
        annotated_image = annotated_image.convert("RGB")
        width, height = annotated_image.size
        
        # Scale image to fit display
        max_width = 850
        max_height = 650
        
        if width > max_width or height > max_height:
            annotated_image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        
        # Convert to QPixmap
        rgb_image = annotated_image.convert('RGB')
        h, w, ch = np.array(rgb_image).shape
        bytes_per_line = ch * w
        qt_image = QPixmap.fromImage(
            QImage(np.array(rgb_image).data, w, h, bytes_per_line, QImage.Format_RGB888)
        )
        
        self.image_label.setPixmap(qt_image)
        self.image_label.setStyleSheet("""
            QLabel {
                border: 3px solid #667eea;
                border-radius: 20px;
                background: white;
                padding: 15px;
            }
        """)
        
        # Update results
        self.update_results_display(detections)
    
    def update_results_display(self, detections):
        # Clear previous results
        self.clear_results()
        
        if not detections:
            no_results_card = StatusCard("warning")
            no_results_layout = QVBoxLayout(no_results_card)
            no_results_layout.setContentsMargins(18, 18, 18, 18)
            
            no_results_label = QLabel("⚠️ No license plates detected")
            no_results_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
            no_results_label.setStyleSheet("color: #e67e22;")
            
            no_results_desc = QLabel("Try uploading a clearer image with visible license plates")
            no_results_desc.setFont(QFont("Segoe UI", 11))
            no_results_desc.setStyleSheet("color: #d68910;")
            
            no_results_layout.addWidget(no_results_label)
            no_results_layout.addWidget(no_results_desc)
            
            self.results_layout.addWidget(no_results_card)
            self.results_layout.addStretch()
            return
        
        for detection in detections:
            plate = detection["plate"]
            
            if plate == "NoText":
                card = StatusCard("warning")
                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(18, 18, 18, 18)
                
                title_label = QLabel("⚠️ Unreadable Plate")
                title_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
                title_label.setStyleSheet("color: #e67e22;")
                
                desc_label = QLabel("Could not extract text from detected plate")
                desc_label.setFont(QFont("Segoe UI", 11))
                desc_label.setStyleSheet("color: #d68910;")
                
                card_layout.addWidget(title_label)
                card_layout.addWidget(desc_label)
                
            else:
                status = self.check_plate_status(plate)
                
                if "OFFENDER" in status:
                    card = StatusCard("danger")
                    offense = self.offender_db.get(plate, {}).get("offense", "Unknown offense")
                    
                    card_layout = QVBoxLayout(card)
                    card_layout.setContentsMargins(18, 18, 18, 18)
                    
                    title_label = QLabel(f"🚨 {plate}")
                    title_label.setFont(QFont("Segoe UI", 15, QFont.Bold))
                    title_label.setStyleSheet("color: #c0392b;")
                    
                    status_label = QLabel(status)
                    status_label.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
                    status_label.setStyleSheet("color: #e74c3c;")
                    
                    offense_label = QLabel(offense)
                    offense_label.setFont(QFont("Segoe UI", 11))
                    offense_label.setStyleSheet("color: #ec7063;")
                    offense_label.setWordWrap(True)
                    
                    card_layout.addWidget(title_label)
                    card_layout.addWidget(status_label)
                    card_layout.addWidget(offense_label)
                    
                else:
                    card = StatusCard("success")
                    
                    card_layout = QVBoxLayout(card)
                    card_layout.setContentsMargins(18, 18, 18, 18)
                    
                    title_label = QLabel(f"✅ {plate}")
                    title_label.setFont(QFont("Segoe UI", 15, QFont.Bold))
                    title_label.setStyleSheet("color: #1e8449;")
                    
                    status_label = QLabel(status)
                    status_label.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
                    status_label.setStyleSheet("color: #27ae60;")
                    
                    card_layout.addWidget(title_label)
                    card_layout.addWidget(status_label)
            
            self.results_layout.addWidget(card)
        
        self.results_layout.addStretch()
    
    def check_plate_status(self, plate_number):
        """Check plate against database and return status"""
        plate_number = plate_number.upper()
        
        if plate_number in self.offender_db:
            status = self.offender_db[plate_number]["status"]
            return f"OFFENDER ({status})"
        else:
            return "CLEAN"
    
    def add_to_database(self):
        if not self.current_results:
            self.show_message("No Plates", "No license plates detected to add to database", "warning")
            return
        
        # Get readable plates
        readable_plates = [r["plate"] for r in self.current_results if r["plate"] != "NoText"]
        
        if not readable_plates:
            self.show_message("No Valid Plates", "No readable license plates detected", "warning")
            return
        
        # Show add dialog
        dialog = AddPlateDialog(readable_plates, self)
        if dialog.exec_() == QDialog.Accepted and dialog.result_data:
            data = dialog.result_data
            self.offender_db[data["plate"]] = {
                "status": data["status"],
                "offense": data["offense"]
            }
            
            self.show_message(
                "Success", 
                f"Plate {data['plate']} added to database as {data['status']}", 
                "success"
            )
            
            # Refresh results display
            self.update_results_display(self.current_results)
    
    def view_database(self):
        dialog = DatabaseDialog(self.offender_db, self)
        dialog.exec_()
    
    def show_message(self, title, message, msg_type="info"):
        msg = QMessageBox(self)
        msg.setWindowTitle(title)
        msg.setText(message)
        
        if msg_type == "warning":
            msg.setIcon(QMessageBox.Warning)
        elif msg_type == "success":
            msg.setIcon(QMessageBox.Information)
        else:
            msg.setIcon(QMessageBox.Information)
        
        msg.setStyleSheet("""
            QMessageBox {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                color: #2c3e50;
                border-radius: 12px;
            }
            QMessageBox QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-weight: 600;
                min-width: 100px;
            }
            QMessageBox QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7c8df0, stop:1 #8a5fb8);
            }
        """)
        msg.exec_()

def main():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Set application palette for modern look
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(248, 249, 250))
    palette.setColor(QPalette.WindowText, QColor(44, 62, 80))
    palette.setColor(QPalette.Base, QColor(255, 255, 255))
    palette.setColor(QPalette.AlternateBase, QColor(243, 244, 246))
    app.setPalette(palette)
    
    # Create and show main window
    window = LicensePlateApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
