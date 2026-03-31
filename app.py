import os
import sys
import shutil
import csv

try:
    import PyQt6
    plugin_path = os.path.join(os.path.dirname(PyQt6.__file__), "Qt6", "plugins", "platforms")
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = plugin_path
except Exception:
    pass

import sqlite3
from datetime import datetime
from PyQt6.QtCore import Qt, QUrl, QPropertyAnimation, QEasingCurve, QSize, QTimer
from PyQt6.QtGui import QPixmap, QColor, QPainter, QPainterPath, QFont, QFontDatabase, QIcon, QLinearGradient, QBrush
from PyQt6.QtWidgets import (
    QApplication, QComboBox, QDateTimeEdit, QDateEdit, QDialog,
    QFileDialog, QFormLayout, QGridLayout, QGroupBox, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow,
    QMenuBar, QMenu, QMessageBox, QPushButton, QPlainTextEdit, QSpinBox,
    QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
    QFrame, QScrollArea, QSizePolicy, QGraphicsDropShadowEffect,
    QStackedWidget,
)
from PyQt6.QtGui import QAction

APP_DIR = os.path.join(os.path.expanduser("~"), ".meal_tracker_app")
DB_PATH = os.path.join(APP_DIR, "meal_tracker.db")
PHOTO_DIR = os.path.join(APP_DIR, "photos")

# ── Apple-inspired palette ──────────────────────────────────────────────────
STYLE = """
QMainWindow, QWidget#root {
    background-color: #F2F2F7;
}

QWidget {
    font-family: -apple-system, "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    color: #1C1C1E;
}

/* ── Cards ── */
QWidget#card {
    background: #FFFFFF;
    border-radius: 16px;
}

/* ── Section titles ── */
QLabel#sectionTitle {
    font-size: 22px;
    font-weight: 700;
    color: #1C1C1E;
    letter-spacing: -0.5px;
}
QLabel#sectionSubtitle {
    font-size: 13px;
    color: #8E8E93;
}
QLabel#statValue {
    font-size: 26px;
    font-weight: 700;
    color: #1C1C1E;
}
QLabel#statLabel {
    font-size: 11px;
    color: #8E8E93;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ── Form labels ── */
QLabel#formLabel {
    font-size: 12px;
    font-weight: 600;
    color: #8E8E93;
    text-transform: uppercase;
    letter-spacing: 0.3px;
}

/* ── Inputs ── */
QPlainTextEdit, QLineEdit, QDateTimeEdit, QComboBox, QSpinBox, QDateEdit {
    background: #F2F2F7;
    border: 1.5px solid #E5E5EA;
    border-radius: 10px;
    padding: 8px 12px;
    font-size: 14px;
    color: #1C1C1E;
    selection-background-color: #007AFF;
}
QPlainTextEdit:focus, QLineEdit:focus, QDateTimeEdit:focus,
QComboBox:focus, QSpinBox:focus, QDateEdit:focus {
    border: 1.5px solid #007AFF;
    background: #FFFFFF;
}
QComboBox::drop-down {
    border: none;
    width: 28px;
}
QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #8E8E93;
    margin-right: 8px;
}
QComboBox QAbstractItemView {
    background: #FFFFFF;
    border: 1px solid #E5E5EA;
    border-radius: 10px;
    selection-background-color: #007AFF;
    selection-color: white;
    padding: 4px;
}
QSpinBox::up-button, QSpinBox::down-button {
    width: 20px;
    border: none;
    background: transparent;
}
QSpinBox::up-arrow {
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid #8E8E93;
}
QSpinBox::down-arrow {
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #8E8E93;
}

/* ── Primary button ── */
QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #32ADE6, stop:1 #007AFF);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 15px;
    font-weight: 600;
    padding: 12px 24px;
    letter-spacing: -0.2px;
}
QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #42BEFF, stop:1 #1A8AFF);
}
QPushButton#primaryBtn:pressed {
    background: #005EC4;
}

/* ── Secondary button ── */
QPushButton#secondaryBtn {
    background: #FFFFFF;
    color: #007AFF;
    border: 1.5px solid #007AFF;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    padding: 10px 20px;
}
QPushButton#secondaryBtn:hover {
    background: #EAF3FF;
}
QPushButton#secondaryBtn:pressed {
    background: #D0E8FF;
}

/* ── Danger button ── */
QPushButton#dangerBtn {
    background: #FFFFFF;
    color: #FF3B30;
    border: 1.5px solid #FF3B30;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    padding: 10px 20px;
}
QPushButton#dangerBtn:hover {
    background: #FFF0EF;
}
QPushButton#dangerBtn:pressed {
    background: #FFD9D7;
}

/* ── Ghost button (icon-only) ── */
QPushButton#ghostBtn {
    background: transparent;
    border: none;
    color: #007AFF;
    font-size: 13px;
    font-weight: 600;
    padding: 6px 10px;
}
QPushButton#ghostBtn:hover { color: #005EC4; }
QPushButton#ghostBtn:disabled { color: #C7C7CC; }

/* ── Table ── */
QTableWidget {
    background: #FFFFFF;
    border: none;
    border-radius: 12px;
    gridline-color: #F2F2F7;
    selection-background-color: #EAF3FF;
    selection-color: #1C1C1E;
    alternate-background-color: #FAFAFA;
}
QTableWidget::item {
    padding: 10px 8px;
    border-bottom: 1px solid #F2F2F7;
}
QTableWidget::item:selected {
    background: #EAF3FF;
    color: #1C1C1E;
}
QHeaderView::section {
    background: #F9F9FB;
    color: #8E8E93;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 10px 8px;
    border: none;
    border-bottom: 1px solid #E5E5EA;
}

/* ── Calendar popup ── */
QCalendarWidget {
    background: #FFFFFF;
    border: 1px solid #E5E5EA;
    border-radius: 12px;
}
QCalendarWidget QWidget#qt_calendar_navigationbar {
    background: #007AFF;
    border-radius: 10px 10px 0px 0px;
    padding: 6px;
}
QCalendarWidget QToolButton {
    background: transparent;
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 600;
    border: none;
    border-radius: 6px;
    padding: 4px 10px;
}
QCalendarWidget QToolButton:hover {
    background: rgba(255,255,255,0.2);
}
QCalendarWidget QToolButton::menu-indicator { image: none; }
QCalendarWidget QSpinBox {
    background: transparent;
    color: #FFFFFF;
    border: none;
    font-size: 14px;
    font-weight: 600;
}
QCalendarWidget QSpinBox::up-button,
QCalendarWidget QSpinBox::down-button { width: 0; }
QCalendarWidget QAbstractItemView {
    background: #FFFFFF;
    color: #1C1C1E;
    selection-background-color: #007AFF;
    selection-color: #FFFFFF;
    outline: none;
    font-size: 13px;
}
QCalendarWidget QAbstractItemView:enabled {
    color: #1C1C1E;
    background: #FFFFFF;
}
QCalendarWidget QAbstractItemView:disabled {
    color: #C7C7CC;
}
/* Day-of-week header row */
QCalendarWidget QWidget { alternate-background-color: #F9F9FB; }

/* ── Scrollbar ── */
QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #C7C7CC;
    border-radius: 3px;
    min-height: 30px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }

/* ── Splitter ── */
QSplitter::handle {
    background: #E5E5EA;
    width: 1px;
}

/* ── Photo drop area ── */
QLabel#photoDropArea {
    border: 2px dashed #C7C7CC;
    border-radius: 14px;
    color: #8E8E93;
    font-size: 13px;
    background: #F9F9FB;
}
QLabel#photoDropArea:hover {
    border-color: #007AFF;
    background: #EAF3FF;
    color: #007AFF;
}

/* ── Pill badge ── */
QLabel#pillBadge {
    background: #EAF3FF;
    color: #007AFF;
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 600;
}

/* ── Tips box ── */
QLabel#tipsBox {
    background: #F0FDF4;
    border: 1px solid #BBF7D0;
    border-radius: 12px;
    padding: 12px 16px;
    color: #166534;
    font-size: 12px;
    line-height: 1.5;
}

/* ── Stat card ── */
QWidget#statCard {
    background: #FFFFFF;
    border-radius: 14px;
}

/* ── Detail list ── */
QListWidget {
    background: #FFFFFF;
    border: none;
    border-radius: 12px;
}
QListWidget::item {
    padding: 9px 14px;
    border-bottom: 1px solid #F2F2F7;
    color: #1C1C1E;
}
QListWidget::item:selected {
    background: #EAF3FF;
    color: #1C1C1E;
}

/* ── Dialog ── */
QDialog {
    background: #F2F2F7;
}
QMessageBox {
    background: #FFFFFF;
}
"""

MEAL_TYPE_COLORS = {
    "Breakfast": "#FF9F0A",
    "Lunch":     "#30D158",
    "Dinner":    "#5E5CE6",
    "Snack":     "#FF6369",
    "Cheat Meal":"#FF3B30",
    "Other":     "#8E8E93",
}


def make_shadow(widget, blur=18, y=4, opacity=0.10):
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, y)
    shadow.setColor(QColor(0, 0, 0, int(opacity * 255)))
    widget.setGraphicsEffect(shadow)
    return shadow


def card(parent=None) -> QWidget:
    w = QWidget(parent)
    w.setObjectName("card")
    make_shadow(w)
    return w


class StatCard(QWidget):
    def __init__(self, label: str, value_label: QLabel, accent: str = "#007AFF", parent=None):
        super().__init__(parent)
        self.setObjectName("statCard")
        make_shadow(self, blur=12, y=3, opacity=0.08)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(2)

        top = QLabel(label)
        top.setObjectName("statLabel")
        value_label.setObjectName("statValue")
        value_label.setStyleSheet(f"font-size:26px;font-weight:700;color:{accent};")

        layout.addWidget(value_label)
        layout.addWidget(top)


class MealTypeBadge(QLabel):
    def __init__(self, meal_type: str, parent=None):
        super().__init__(parent)
        color = MEAL_TYPE_COLORS.get(meal_type, "#8E8E93")
        self.setText(meal_type)
        self.setStyleSheet(f"""
            background: {color}22;
            color: {color};
            border-radius: 8px;
            padding: 2px 8px;
            font-size: 11px;
            font-weight: 700;
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)


class DatabaseManager:
    def __init__(self, db_path: str):
        os.makedirs(APP_DIR, exist_ok=True)
        os.makedirs(PHOTO_DIR, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meal_datetime TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            foods TEXT NOT NULL,
            notes TEXT,
            hunger_before INTEGER DEFAULT 0,
            hunger_after INTEGER DEFAULT 0,
            glucose_before INTEGER,
            glucose_after INTEGER,
            photo_path TEXT,
            created_at TEXT NOT NULL
        )
        """)
        self.conn.commit()

    def insert_meal(self, payload: dict):
        self.conn.execute("""
        INSERT INTO meals (
            meal_datetime, meal_type, foods, notes,
            hunger_before, hunger_after,
            glucose_before, glucose_after,
            photo_path, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            payload["meal_datetime"], payload["meal_type"], payload["foods"],
            payload.get("notes", ""), payload.get("hunger_before", 0),
            payload.get("hunger_after", 0), payload.get("glucose_before"),
            payload.get("glucose_after"), payload.get("photo_path", ""),
            datetime.now().isoformat(timespec="seconds"),
        ))
        self.conn.commit()

    def fetch_recent_meals(self, limit: int = 100):
        cursor = self.conn.execute("""
        SELECT id, meal_datetime, meal_type, foods, notes,
               hunger_before, hunger_after,
               glucose_before, glucose_after, photo_path
        FROM meals ORDER BY datetime(meal_datetime) DESC LIMIT ?
        """, (limit,))
        return cursor.fetchall()

    def fetch_meals_by_date_range(self, start_date: str, end_date: str):
        cursor = self.conn.execute("""
        SELECT id, meal_datetime, meal_type, foods, notes,
               hunger_before, hunger_after,
               glucose_before, glucose_after, photo_path
        FROM meals
        WHERE date(meal_datetime) >= date(?) AND date(meal_datetime) <= date(?)
        ORDER BY datetime(meal_datetime) ASC
        """, (start_date, end_date))
        return cursor.fetchall()

    def update_meal_photo(self, meal_id: int, photo_path: str):
        self.conn.execute("UPDATE meals SET photo_path = ? WHERE id = ?", (photo_path, meal_id))
        self.conn.commit()

    def fetch_today_summary(self):
        cursor = self.conn.execute("""
        SELECT COUNT(*),
               AVG(CASE WHEN glucose_before IS NOT NULL THEN glucose_before END),
               AVG(CASE WHEN glucose_after IS NOT NULL THEN glucose_after END),
               AVG(hunger_before), AVG(hunger_after)
        FROM meals WHERE date(meal_datetime) = date('now', 'localtime')
        """)
        return cursor.fetchone()

    def delete_meal(self, meal_id: int):
        """Delete meal and its associated photo file from disk."""
        row = self.conn.execute(
            "SELECT photo_path FROM meals WHERE id = ?", (meal_id,)
        ).fetchone()
        if row and row[0]:
            photo_path = row[0].strip()
            if photo_path and os.path.exists(photo_path):
                try:
                    os.remove(photo_path)
                except OSError:
                    pass
        self.conn.execute("DELETE FROM meals WHERE id = ?", (meal_id,))
        self.conn.commit()


class MealTrackerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager(DB_PATH)
        self.selected_photo_source = ""
        self.current_selected_meal_id = None
        self.current_preview_path = None

        self.setWindowTitle("PMealTracker")
        self.resize(1280, 820)
        self.setObjectName("root")
        self.build_menu()
        self.build_ui()
        self.load_meals()
        self.refresh_summary()

    def build_menu(self):
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background: #F2F2F7;
                color: #1C1C1E;
                font-size: 13px;
                spacing: 4px;
                padding: 2px 6px;
                border-bottom: 1px solid #E5E5EA;
            }
            QMenuBar::item {
                background: transparent;
                padding: 5px 10px;
                border-radius: 6px;
            }
            QMenuBar::item:selected {
                background: #E5E5EA;
            }
            QMenu {
                background: #FFFFFF;
                border: 1px solid #E5E5EA;
                border-radius: 10px;
                padding: 6px 0px;
            }
            QMenu::item {
                padding: 8px 28px 8px 16px;
                color: #1C1C1E;
                font-size: 13px;
            }
            QMenu::item:selected {
                background: #007AFF;
                color: white;
                border-radius: 6px;
                margin: 0px 4px;
            }
            QMenu::separator {
                height: 1px;
                background: #E5E5EA;
                margin: 4px 0px;
            }
        """)

        # ── File menu
        file_menu = menubar.addMenu("File")

        export_action = QAction("Export Report…", self)
        export_action.setShortcut("Ctrl+E")
        export_action.triggered.connect(self.export_report)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        quit_action = QAction("Quit PMealTracker", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(QApplication.instance().quit)
        file_menu.addAction(quit_action)

        # ── Help menu
        help_menu = menubar.addMenu("Help")

        about_action = QAction("About PMealTracker", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def show_about(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("About PMealTracker")
        dialog.setFixedSize(380, 320)
        dialog.setStyleSheet("background: #FFFFFF; border-radius: 16px;")

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(36, 36, 36, 32)
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # App icon placeholder — a big emoji
        icon_lbl = QLabel("🥗")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("font-size: 56px; background: transparent;")
        layout.addWidget(icon_lbl)

        app_name = QLabel("PMealTracker")
        app_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        app_name.setStyleSheet(
            "font-size: 22px; font-weight: 700; color: #1C1C1E;"
            "letter-spacing: -0.5px; background: transparent;"
        )
        layout.addWidget(app_name)

        tagline = QLabel("Personal Meal Tracker")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setStyleSheet("font-size: 13px; color: #8E8E93; background: transparent;")
        layout.addWidget(tagline)

        version = QLabel("Version 0.1.0")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet(
            "font-size: 12px; color: #007AFF; font-weight: 600;"
            "background: #EAF3FF; border-radius: 8px; padding: 3px 12px;"
        )
        layout.addWidget(version)

        layout.addSpacing(10)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("color: #E5E5EA;")
        layout.addWidget(divider)

        layout.addSpacing(4)

        author = QLabel("Created by  <b>Aniket Maithani</b>")
        author.setAlignment(Qt.AlignmentFlag.AlignCenter)
        author.setStyleSheet("font-size: 13px; color: #3C3C43; background: transparent;")
        layout.addWidget(author)

        close_btn = QPushButton("OK")
        close_btn.setObjectName("primaryBtn")
        close_btn.setFixedWidth(120)
        close_btn.setMinimumHeight(40)
        close_btn.clicked.connect(dialog.accept)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        btn_row.addStretch()
        layout.addSpacing(10)
        layout.addLayout(btn_row)

        dialog.exec()

    def build_ui(self):
        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)

        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(20, 20, 20, 20)
        root_layout.setSpacing(16)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(1)
        root_layout.addWidget(splitter)

        left = self.build_form_panel()
        right = self.build_history_panel()

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([420, 860])

    # ── LEFT PANEL ──────────────────────────────────────────────────────────

    def build_form_panel(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        container.setObjectName("root")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(14)

        # ── Header
        hdr = QLabel("Log a Meal")
        hdr.setObjectName("sectionTitle")
        sub = QLabel("Track what you eat, how hungry you are, and your glucose levels.")
        sub.setObjectName("sectionSubtitle")
        sub.setWordWrap(True)
        layout.addWidget(hdr)
        layout.addWidget(sub)

        # ── Form card
        form_card = card()
        form_inner = QVBoxLayout(form_card)
        form_inner.setContentsMargins(20, 20, 20, 20)
        form_inner.setSpacing(14)

        def field_block(label_text, widget):
            block = QWidget()
            bl = QVBoxLayout(block)
            bl.setContentsMargins(0, 0, 0, 0)
            bl.setSpacing(5)
            lbl = QLabel(label_text)
            lbl.setObjectName("formLabel")
            bl.addWidget(lbl)
            bl.addWidget(widget)
            return block

        self.meal_datetime = QDateTimeEdit()
        self.meal_datetime.setCalendarPopup(True)
        self.meal_datetime.setDateTime(datetime.now())
        self.meal_datetime.setDisplayFormat("dd MMM yyyy  hh:mm AP")

        self.meal_type = QComboBox()
        self.meal_type.addItems(["Breakfast", "Lunch", "Dinner", "Snack", "Cheat Meal", "Other"])

        self.foods_input = QPlainTextEdit()
        self.foods_input.setPlaceholderText("e.g.  2 roti\nPaneer bhurji\nSalad\nButtermilk")
        self.foods_input.setFixedHeight(110)

        self.notes_input = QPlainTextEdit()
        self.notes_input.setPlaceholderText("Mood, cravings, outside food, overeating…")
        self.notes_input.setFixedHeight(76)

        # Hunger row
        hunger_row = QWidget()
        hr_layout = QHBoxLayout(hunger_row)
        hr_layout.setContentsMargins(0, 0, 0, 0)
        hr_layout.setSpacing(10)

        self.hunger_before = QSpinBox()
        self.hunger_before.setRange(0, 10)
        self.hunger_before.setValue(5)

        self.hunger_after = QSpinBox()
        self.hunger_after.setRange(0, 10)
        self.hunger_after.setValue(3)

        hr_layout.addWidget(field_block("Hunger Before (0-10)", self.hunger_before))
        hr_layout.addWidget(field_block("Hunger After (0-10)", self.hunger_after))

        # Glucose row
        glucose_row = QWidget()
        gr_layout = QHBoxLayout(glucose_row)
        gr_layout.setContentsMargins(0, 0, 0, 0)
        gr_layout.setSpacing(10)

        self.glucose_before = QLineEdit()
        self.glucose_before.setPlaceholderText("e.g. 126")
        self.glucose_after = QLineEdit()
        self.glucose_after.setPlaceholderText("e.g. 162")

        gr_layout.addWidget(field_block("Sugar Before (mg/dL)", self.glucose_before))
        gr_layout.addWidget(field_block("Sugar After (mg/dL)", self.glucose_after))

        # Photo drop area
        self.form_photo_preview = QLabel("📷  Tap to add a photo")
        self.form_photo_preview.setObjectName("photoDropArea")
        self.form_photo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.form_photo_preview.setFixedHeight(150)
        self.form_photo_preview.setCursor(Qt.CursorShape.PointingHandCursor)
        self.form_photo_preview.mousePressEvent = lambda _: self.pick_photo()

        form_inner.addWidget(field_block("Date & Time", self.meal_datetime))
        form_inner.addWidget(field_block("Meal Type", self.meal_type))
        form_inner.addWidget(field_block("What I Ate", self.foods_input))
        form_inner.addWidget(field_block("Notes", self.notes_input))
        form_inner.addWidget(hunger_row)
        form_inner.addWidget(glucose_row)
        form_inner.addWidget(QLabel("Meal Photo") if False else field_block("Meal Photo", self.form_photo_preview))

        layout.addWidget(form_card)

        # ── Action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.save_button = QPushButton("  Save Meal")
        self.save_button.setObjectName("primaryBtn")
        self.save_button.setMinimumHeight(46)
        self.save_button.clicked.connect(self.save_meal)

        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("secondaryBtn")
        self.clear_button.setMinimumHeight(46)
        self.clear_button.clicked.connect(self.clear_form)

        btn_row.addWidget(self.save_button, 3)
        btn_row.addWidget(self.clear_button, 1)
        layout.addLayout(btn_row)

        # ── Tips
        tips = QLabel(
            "💡  Log honestly — even cheat meals.\n"
            "📸  Photos help you spot patterns over time.\n"
            "📊  Check glucose regularly for best insights."
        )
        tips.setObjectName("tipsBox")
        tips.setWordWrap(True)
        layout.addWidget(tips)
        layout.addStretch()

        scroll.setWidget(container)
        return scroll

    # ── RIGHT PANEL ─────────────────────────────────────────────────────────

    def build_history_panel(self):
        panel = QWidget()
        panel.setObjectName("root")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        # ── Header + export
        top_row = QHBoxLayout()
        hdr = QLabel("Recent Meals")
        hdr.setObjectName("sectionTitle")
        top_row.addWidget(hdr)
        top_row.addStretch()

        self.export_button = QPushButton("Export CSV")
        self.export_button.setObjectName("secondaryBtn")
        self.export_button.setMinimumHeight(36)
        self.export_button.clicked.connect(self.export_report)
        top_row.addWidget(self.export_button)
        layout.addLayout(top_row)

        # ── Today summary stat cards
        self.summary_meals = QLabel("0")
        self.summary_avg_before = QLabel("—")
        self.summary_avg_after = QLabel("—")
        self.summary_hunger_before = QLabel("—")
        self.summary_hunger_after = QLabel("—")

        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)
        stats_row.addWidget(StatCard("Meals Today", self.summary_meals, "#007AFF"))
        stats_row.addWidget(StatCard("Avg Sugar Before", self.summary_avg_before, "#FF9F0A"))
        stats_row.addWidget(StatCard("Avg Sugar After", self.summary_avg_after, "#FF3B30"))
        stats_row.addWidget(StatCard("Hunger Before", self.summary_hunger_before, "#30D158"))
        stats_row.addWidget(StatCard("Hunger After", self.summary_hunger_after, "#5E5CE6"))
        layout.addLayout(stats_row)

        # ── Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Date & Time", "Type", "Foods", "Hunger B", "Hunger A", "Sugar B", "Sugar A"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.itemSelectionChanged.connect(self.show_selected_meal)
        self.table.setShowGrid(False)
        make_shadow(self.table, blur=14, y=3, opacity=0.07)
        layout.addWidget(self.table, 2)

        # ── Bottom split: photo + detail
        bottom_split = QSplitter(Qt.Orientation.Horizontal)
        bottom_split.setHandleWidth(1)

        # Photo card
        photo_card = card()
        photo_layout = QVBoxLayout(photo_card)
        photo_layout.setContentsMargins(16, 16, 16, 16)
        photo_layout.setSpacing(10)

        ph_title = QLabel("Photo Preview")
        ph_title.setStyleSheet("font-weight:700;font-size:14px;color:#1C1C1E;")
        photo_layout.addWidget(ph_title)

        self.preview_image = QLabel("No image selected")
        self.preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_image.setMinimumHeight(210)
        self.preview_image.setStyleSheet(
            "border: 1.5px dashed #C7C7CC; border-radius: 12px;"
            "background: #F9F9FB; color: #8E8E93; font-size:13px;"
        )
        photo_layout.addWidget(self.preview_image, 1)

        ph_btns = QHBoxLayout()
        self.open_image_btn = QPushButton("View Full Size")
        self.open_image_btn.setObjectName("ghostBtn")
        self.open_image_btn.setEnabled(False)
        self.open_image_btn.clicked.connect(self.open_full_image)

        self.upload_new_photo_btn = QPushButton("Replace Photo")
        self.upload_new_photo_btn.setObjectName("ghostBtn")
        self.upload_new_photo_btn.setEnabled(False)
        self.upload_new_photo_btn.clicked.connect(self.upload_new_photo_for_meal)

        ph_btns.addWidget(self.open_image_btn)
        ph_btns.addWidget(self.upload_new_photo_btn)
        photo_layout.addLayout(ph_btns)

        # Detail card
        detail_card = card()
        detail_layout = QVBoxLayout(detail_card)
        detail_layout.setContentsMargins(16, 16, 16, 16)
        detail_layout.setSpacing(10)

        det_title = QLabel("Meal Details")
        det_title.setStyleSheet("font-weight:700;font-size:14px;color:#1C1C1E;")
        detail_layout.addWidget(det_title)

        self.detail_text = QListWidget()
        self.detail_text.setStyleSheet(
            "QListWidget { background: #F9F9FB; border-radius:10px; border: none; }"
            "QListWidget::item { padding:8px 12px; border-bottom:1px solid #E5E5EA; }"
        )
        detail_layout.addWidget(self.detail_text, 1)

        # Action buttons under detail
        act_row = QHBoxLayout()
        act_row.setSpacing(8)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setObjectName("secondaryBtn")
        self.refresh_button.setMinimumHeight(38)
        self.refresh_button.clicked.connect(self.load_meals)

        self.delete_button = QPushButton("Delete Meal")
        self.delete_button.setObjectName("dangerBtn")
        self.delete_button.setMinimumHeight(38)
        self.delete_button.clicked.connect(self.delete_selected_meal)

        act_row.addWidget(self.refresh_button)
        act_row.addWidget(self.delete_button)
        detail_layout.addLayout(act_row)

        bottom_split.addWidget(photo_card)
        bottom_split.addWidget(detail_card)
        bottom_split.setSizes([340, 360])
        layout.addWidget(bottom_split, 3)

        return panel

    # ── Logic ────────────────────────────────────────────────────────────────

    def pick_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choose Meal Photo", "", "Images (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if file_path:
            self.selected_photo_source = file_path
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(
                    300, 150,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self.form_photo_preview.setPixmap(scaled)
                self.form_photo_preview.setStyleSheet(
                    "border: 2px solid #30D158; border-radius: 14px; background: #F0FDF4;"
                )
            else:
                self.form_photo_preview.setText(os.path.basename(file_path))

    def validate_int_or_none(self, value: str, field_name: str):
        value = value.strip()
        if not value:
            return None
        if not value.isdigit():
            raise ValueError(f"{field_name} must be a whole number.")
        return int(value)

    def copy_photo(self, src_path: str) -> str:
        if not src_path or not os.path.exists(src_path):
            return ""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext = os.path.splitext(src_path)[1] or ".jpg"
        dest_path = os.path.join(PHOTO_DIR, f"meal_{timestamp}{ext}")
        shutil.copy2(src_path, dest_path)
        return dest_path

    def save_meal(self):
        foods = self.foods_input.toPlainText().strip()
        if not foods:
            QMessageBox.warning(self, "Missing Data", "Please enter what you ate.")
            return
        try:
            glucose_before = self.validate_int_or_none(self.glucose_before.text(), "Sugar before meal")
            glucose_after = self.validate_int_or_none(self.glucose_after.text(), "Sugar after meal")
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid Value", str(exc))
            return

        photo_path = self.copy_photo(self.selected_photo_source) if self.selected_photo_source else ""

        self.db.insert_meal({
            "meal_datetime": self.meal_datetime.dateTime().toPyDateTime().isoformat(timespec="seconds"),
            "meal_type": self.meal_type.currentText(),
            "foods": foods,
            "notes": self.notes_input.toPlainText().strip(),
            "hunger_before": self.hunger_before.value(),
            "hunger_after": self.hunger_after.value(),
            "glucose_before": glucose_before,
            "glucose_after": glucose_after,
            "photo_path": photo_path,
        })

        # Flash the button green briefly
        self.save_button.setText("  ✓  Saved!")
        self.save_button.setStyleSheet(
            "background: #30D158; color: white; border:none; border-radius:12px;"
            "font-size:15px; font-weight:600; padding:12px 24px;"
        )
        QTimer.singleShot(1500, self._reset_save_button)

        self.clear_form()
        self.load_meals()
        self.refresh_summary()

    def _reset_save_button(self):
        self.save_button.setText("  Save Meal")
        self.save_button.setObjectName("primaryBtn")
        self.save_button.setStyleSheet("")  # revert to stylesheet

    def clear_form(self):
        self.meal_datetime.setDateTime(datetime.now())
        self.meal_type.setCurrentIndex(0)
        self.foods_input.clear()
        self.notes_input.clear()
        self.hunger_before.setValue(5)
        self.hunger_after.setValue(3)
        self.glucose_before.clear()
        self.glucose_after.clear()
        self.selected_photo_source = ""
        self.form_photo_preview.clear()
        self.form_photo_preview.setText("📷  Tap to add a photo")
        self.form_photo_preview.setStyleSheet("")

    def load_meals(self):
        rows = self.db.fetch_recent_meals(limit=100)
        self.table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):
            meal_id, meal_dt, meal_type, foods, notes, hb, ha, gb, ga, photo_path = row
            has_photo = "📷" if photo_path and os.path.exists(photo_path) else ""
            items = [
                str(meal_id),
                meal_dt.replace("T", "  "),
                meal_type,
                f"{foods.replace(chr(10), ', ')[:50]}…" if len(foods) > 50 else foods.replace("\n", ", "),
                str(hb),
                str(ha),
                "" if gb is None else str(gb),
                "" if ga is None else str(ga),
            ]
            for col, value in enumerate(items):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                if col == 2:  # meal type — colorise
                    color = MEAL_TYPE_COLORS.get(meal_type, "#8E8E93")
                    item.setForeground(QColor(color))
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)
                self.table.setItem(row_index, col, item)

        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(3, 200)  # foods col wider
        self.refresh_summary()

        if len(rows) > 0:
            self.table.selectRow(0)

    def refresh_summary(self):
        total, avg_before, avg_after, avg_hb, avg_ha = self.db.fetch_today_summary()
        self.summary_meals.setText(str(total or 0))
        self.summary_avg_before.setText("—" if avg_before is None else f"{avg_before:.0f}")
        self.summary_avg_after.setText("—" if avg_after is None else f"{avg_after:.0f}")
        self.summary_hunger_before.setText("—" if avg_hb is None else f"{avg_hb:.1f}")
        self.summary_hunger_after.setText("—" if avg_ha is None else f"{avg_ha:.1f}")

    def show_selected_meal(self):
        selected = self.table.selectedItems()
        if not selected:
            self.upload_new_photo_btn.setEnabled(False)
            return

        row_index = selected[0].row()
        meal_id_item = self.table.item(row_index, 0)
        if meal_id_item is None:
            self.upload_new_photo_btn.setEnabled(False)
            return

        meal_id = int(meal_id_item.text())
        self.current_selected_meal_id = meal_id
        self.upload_new_photo_btn.setEnabled(True)

        rows = self.db.fetch_recent_meals(limit=200)
        matching = [r for r in rows if r[0] == meal_id]
        if not matching:
            return

        row = matching[0]
        meal_id, meal_dt, meal_type, foods, notes, hb, ha, gb, ga, photo_path = row

        self.detail_text.clear()
        icon_map = {
            "Date/Time": "🕐", "Type": "🍽", "Foods": "🥗",
            "Notes": "📝", "Hunger Before": "😋", "Hunger After": "😌",
            "Sugar Before": "📊", "Sugar After": "📈",
        }
        details = [
            ("Date/Time", meal_dt.replace("T", "  ")),
            ("Type", meal_type),
            ("Foods", foods),
            ("Notes", notes or "—"),
            ("Hunger Before", str(hb)),
            ("Hunger After", str(ha)),
            ("Sugar Before", str(gb) if gb is not None else "—"),
            ("Sugar After", str(ga) if ga is not None else "—"),
        ]
        for key, val in details:
            icon = icon_map.get(key, "•")
            item = QListWidgetItem(f"  {icon}  {key}:  {val}")
            self.detail_text.addItem(item)

        if photo_path and os.path.exists(photo_path):
            self.current_preview_path = photo_path
            self.open_image_btn.setEnabled(True)
            pixmap = QPixmap(photo_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(
                    330, 220,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                self.preview_image.setPixmap(scaled)
                self.preview_image.setStyleSheet(
                    "border: 1.5px solid #E5E5EA; border-radius: 12px;"
                    "background: #F9F9FB;"
                )
                return

        self.current_preview_path = None
        self.open_image_btn.setEnabled(False)
        self.preview_image.clear()
        self.preview_image.setText("No image")
        self.preview_image.setStyleSheet(
            "border: 1.5px dashed #C7C7CC; border-radius: 12px;"
            "background: #F9F9FB; color: #8E8E93;"
        )

    def delete_selected_meal(self):
        if self.current_selected_meal_id is None:
            QMessageBox.warning(self, "No Selection", "Please select a meal to delete.")
            return

        reply = QMessageBox.question(
            self, "Delete Meal",
            "Delete this meal entry and its photo permanently?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_meal(self.current_selected_meal_id)  # photo deleted inside here
            self.current_selected_meal_id = None
            self.current_preview_path = None
            self.open_image_btn.setEnabled(False)
            self.upload_new_photo_btn.setEnabled(False)
            self.preview_image.clear()
            self.preview_image.setText("No image")
            self.detail_text.clear()
            self.load_meals()
            self.refresh_summary()

    def open_full_image(self):
        if self.current_preview_path and os.path.exists(self.current_preview_path):
            import subprocess
            subprocess.call(["open", self.current_preview_path])

    def upload_new_photo_for_meal(self):
        if self.current_selected_meal_id is None:
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choose New Meal Photo", "", "Images (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if file_path:
            dest_path = self.copy_photo(file_path)
            if dest_path:
                self.db.update_meal_photo(self.current_selected_meal_id, dest_path)
                QMessageBox.information(self, "Photo Updated", "Photo replaced successfully.")
                self.load_meals()
                for i in range(self.table.rowCount()):
                    item = self.table.item(i, 0)
                    if item and int(item.text()) == self.current_selected_meal_id:
                        self.table.selectRow(i)
                        break

    def export_report(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Export Meals")
        dialog.setMinimumWidth(320)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("Export Date Range")
        title.setObjectName("sectionTitle")
        title.setStyleSheet("font-size:18px;font-weight:700;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)
        import datetime as dt_module

        start_date_edit = QDateEdit()
        start_date_edit.setCalendarPopup(True)
        start_date_edit.setDate(dt_module.datetime.now().date() - dt_module.timedelta(days=7))

        end_date_edit = QDateEdit()
        end_date_edit.setCalendarPopup(True)
        end_date_edit.setDate(dt_module.datetime.now().date())

        form.addRow("From:", start_date_edit)
        form.addRow("To:", end_date_edit)
        layout.addLayout(form)

        btn_row = QHBoxLayout()
        export_btn = QPushButton("Export to CSV")
        export_btn.setObjectName("primaryBtn")
        export_btn.setMinimumHeight(42)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.setMinimumHeight(42)

        export_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)
        btn_row.addWidget(export_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        if dialog.exec():
            start_date_str = start_date_edit.date().toString("yyyy-MM-dd")
            end_date_str = end_date_edit.date().toString("yyyy-MM-dd")
            rows = self.db.fetch_meals_by_date_range(start_date_str, end_date_str)
            if not rows:
                QMessageBox.information(self, "No Data", "No meals found in this date range.")
                return

            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save Report",
                f"meal_report_{start_date_str}_to_{end_date_str}.csv",
                "CSV Files (*.csv)"
            )
            if file_path:
                try:
                    with open(file_path, "w", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerow([
                            "ID", "Date/Time", "Type", "Foods", "Notes",
                            "Hunger Before", "Hunger After",
                            "Sugar Before", "Sugar After", "Photo Path"
                        ])
                        for row in rows:
                            writer.writerow(row)
                    QMessageBox.information(self, "Exported", f"Saved to:\n{file_path}")
                except Exception as e:
                    QMessageBox.critical(self, "Export Error", str(e))


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = MealTrackerWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()