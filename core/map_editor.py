from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QColorDialog, QSpinBox, QGroupBox, QFileDialog,
    QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt, QPoint, pyqtSignal
from PyQt6.QtGui import QImage, QPainter, QPen, QColor, QPixmap
import os


class MapCanvas(QWidget):
    """Холст для рисования карты"""
    
    def __init__(self, width=800, height=600):
        super().__init__()
        self.image = QImage(width, height, QImage.Format.Format_RGB32)
        self.image.fill(Qt.GlobalColor.white)
        
        self.drawing = False
        self.last_point = QPoint()
        
        # Параметры кисти
        self.pen_color = QColor(Qt.GlobalColor.black)
        self.pen_width = 3
        self.pen_style = Qt.PenStyle.SolidLine
        
        self.setMinimumSize(width, height)
        self.setMaximumSize(width, height)
    
    def paintEvent(self, event):
        """Отрисовка холста"""
        painter = QPainter(self)
        painter.drawImage(0, 0, self.image)
    
    def mousePressEvent(self, event):
        """Начало рисования"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = True
            self.last_point = event.pos()
    
    def mouseMoveEvent(self, event):
        """Рисование при движении мыши"""
        if self.drawing and (event.buttons() & Qt.MouseButton.LeftButton):
            painter = QPainter(self.image)
            pen = QPen(self.pen_color, self.pen_width, self.pen_style, 
                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.drawLine(self.last_point, event.pos())
            
            self.last_point = event.pos()
            self.update()
    
    def mouseReleaseEvent(self, event):
        """Конец рисования"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drawing = False
    
    def set_pen_color(self, color):
        """Установка цвета кисти"""
        self.pen_color = color
    
    def set_pen_width(self, width):
        """Установка толщины кисти"""
        self.pen_width = width
    
    def set_pen_style(self, style):
        """Установка стиля линии"""
        self.pen_style = style
    
    def clear_canvas(self):
        """Очистка холста"""
        self.image.fill(Qt.GlobalColor.white)
        self.update()
    
    def get_image(self):
        """Получить изображение"""
        return self.image
    
    def load_image(self, filepath):
        """Загрузить изображение"""
        loaded_image = QImage(filepath)
        if not loaded_image.isNull():
            self.image = loaded_image.scaled(
                self.width(), self.height(),
                Qt.AspectRatioMode.KeepAspectRatio
            )
            self.update()
            return True
        return False


class MapEditor(QWidget):
    """
    Графический редактор карт для квестов.
    Размер карты: 800x600 пикселей
    """
    
    # Сигнал сохранения карты
    map_saved = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.init_ui()
    
    def init_ui(self):
        """Инициализация интерфейса"""
        main_layout = QHBoxLayout()
        
        # Левая панель - холст
        canvas_layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("🗺️ Редактор карт квестов")
        title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            padding: 10px;
            background-color: #3498db;
            color: white;
            border-radius: 5px;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        canvas_layout.addWidget(title)
        
        # Холст для рисования
        self.canvas = MapCanvas(800, 600)
        self.canvas.setStyleSheet("border: 2px solid #34495e;")
        canvas_layout.addWidget(self.canvas)
        
        main_layout.addLayout(canvas_layout, 3)
        
        # Правая панель - инструменты
        tools_panel = self._create_tools_panel()
        main_layout.addWidget(tools_panel, 1)
        
        self.setLayout(main_layout)
    
    def _create_tools_panel(self) -> QWidget:
        """Создает панель инструментов"""
        panel = QWidget()
        layout = QVBoxLayout()
        
        # Группа: Инструменты рисования
        draw_group = QGroupBox("🎨 Инструменты рисования")
        draw_layout = QVBoxLayout()
        
        # Выбор цвета
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Цвет:"))
        
        self.color_button = QPushButton()
        self.color_button.setFixedSize(50, 30)
        self.color_button.setStyleSheet("background-color: black; border: 2px solid #34495e;")
        self.color_button.clicked.connect(self._choose_color)
        color_layout.addWidget(self.color_button)
        
        draw_layout.addLayout(color_layout)
        
        # Быстрые цвета
        quick_colors_layout = QHBoxLayout()
        quick_colors = [
            ("Чёрный", "#000000"),
            ("Красный", "#e74c3c"),
            ("Зелёный", "#27ae60"),
            ("Синий", "#3498db"),
            ("Коричневый", "#8b4513")
        ]
        
        for name, color in quick_colors:
            btn = QPushButton()
            btn.setFixedSize(30, 30)
            btn.setStyleSheet(f"background-color: {color}; border: 1px solid #34495e;")
            btn.setToolTip(name)
            btn.clicked.connect(lambda checked, c=color: self._set_color(c))
            quick_colors_layout.addWidget(btn)
        
        draw_layout.addLayout(quick_colors_layout)
        
        # Толщина кисти
        width_layout = QHBoxLayout()
        width_layout.addWidget(QLabel("Толщина:"))
        
        self.width_spin = QSpinBox()
        self.width_spin.setRange(1, 20)
        self.width_spin.setValue(3)
        self.width_spin.valueChanged.connect(self.canvas.set_pen_width)
        width_layout.addWidget(self.width_spin)
        
        draw_layout.addLayout(width_layout)
        
        # Стиль линии
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Стиль:"))
        
        self.style_combo = QComboBox()
        self.style_combo.addItems(["Сплошная", "Пунктир", "Точки"])
        self.style_combo.currentIndexChanged.connect(self._change_pen_style)
        style_layout.addWidget(self.style_combo)
        
        draw_layout.addLayout(style_layout)
        
        draw_group.setLayout(draw_layout)
        layout.addWidget(draw_group)
        
        # Группа: Маркеры
        markers_group = QGroupBox("📍 Добавить маркеры")
        markers_layout = QVBoxLayout()
        
        marker_info = QLabel(
            "Кликайте по карте, чтобы добавлять:\n"
            "• Города 🏰\n"
            "• Локации 🗺️\n"
            "• Коричневые границы"
        )
        marker_info.setWordWrap(True)
        marker_info.setStyleSheet("color: #7f8c8d; font-size: 11px; padding: 5px;")
        markers_layout.addWidget(marker_info)
        
        markers_group.setLayout(markers_layout)
        layout.addWidget(markers_group)
        
        # Группа: Действия
        actions_group = QGroupBox("⚡ Действия")
        actions_layout = QVBoxLayout()
        
        clear_btn = QPushButton("🗑️ Очистить карту")
        clear_btn.clicked.connect(self._clear_map)
        actions_layout.addWidget(clear_btn)
        
        save_btn = QPushButton("💾 Сохранить карту")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 10px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        save_btn.clicked.connect(self._save_map)
        actions_layout.addWidget(save_btn)
        
        load_btn = QPushButton("📂 Загрузить карту")
        load_btn.clicked.connect(self._load_map)
        actions_layout.addWidget(load_btn)
        
        export_btn = QPushButton("📤 Экспорт PNG/JPG")
        export_btn.clicked.connect(self._export_map)
        actions_layout.addWidget(export_btn)
        
        actions_group.setLayout(actions_layout)
        layout.addWidget(actions_group)
        
        # Информация
        info_label = QLabel(
            "💡 Размер карты: 800×600px\n"
            "Рисуйте маршруты и локации!"
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("""
            background-color: #ecf0f1;
            padding: 10px;
            border-radius: 5px;
            font-size: 11px;
            color: #2c3e50;
        """)
        layout.addWidget(info_label)
        
        layout.addStretch()
        
        panel.setLayout(layout)
        return panel
    
    def _choose_color(self):
        """Выбор цвета через диалог"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.canvas.set_pen_color(color)
            self.color_button.setStyleSheet(
                f"background-color: {color.name()}; border: 2px solid #34495e;"
            )
    
    def _set_color(self, color_hex):
        """Быстрая установка цвета"""
        color = QColor(color_hex)
        self.canvas.set_pen_color(color)
        self.color_button.setStyleSheet(
            f"background-color: {color_hex}; border: 2px solid #34495e;"
        )
    
    def _change_pen_style(self, index):
        """Изменение стиля линии"""
        styles = [
            Qt.PenStyle.SolidLine,
            Qt.PenStyle.DashLine,
            Qt.PenStyle.DotLine
        ]
        self.canvas.set_pen_style(styles[index])
    
    def _clear_map(self):
        """Очистка карты"""
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите очистить карту?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.canvas.clear_canvas()
    
    def _save_map(self):
        """Сохранение карты"""
        if not os.path.exists("maps"):
            os.makedirs("maps")
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить карту",
            "maps/quest_map.png",
            "PNG Images (*.png);;JPEG Images (*.jpg)"
        )
        
        if file_path:
            if self.canvas.get_image().save(file_path):
                self.current_file = file_path
                self.map_saved.emit(file_path)
                QMessageBox.information(
                    self,
                    "Успех!",
                    f"Карта сохранена:\n{file_path}\n\n+5 XP за сохранение карты!"
                )
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сохранить карту!")
    
    def _load_map(self):
        """Загрузка карты"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Загрузить карту",
            "maps/",
            "Images (*.png *.jpg *.jpeg)"
        )
        
        if file_path:
            if self.canvas.load_image(file_path):
                self.current_file = file_path
                QMessageBox.information(self, "Успех!", "Карта загружена!")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось загрузить карту!")
    
    def _export_map(self):
        """Экспорт карты"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Экспорт карты",
            "quest_map_export.png",
            "PNG Images (*.png);;JPEG Images (*.jpg)"
        )
        
        if file_path:
            if self.canvas.get_image().save(file_path):
                QMessageBox.information(
                    self,
                    "Экспорт завершён!",
                    f"Карта экспортирована:\n{file_path}"
                )
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось экспортировать карту!")